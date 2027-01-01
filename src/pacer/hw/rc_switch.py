# RC transmitter switch input overview:
#   - [FOR PI]:              RCSwitchReading, PulseWidthSwitchEstimator, LgpioRCSwitch
#   - [FOR PC TESTING]:      MockRCSwitch
#   - [FOR PI + PC TESTING]: RCSwitch, create_rc_switch
#
# Design overview:
#   - Physical chain: FlySky FS-iA10B CH6 Top Pin (S) -> 2 kOhm inline resistor
#     -> Pi 5 GPIO 27 (Pin 13) both-edge interrupts -> `PulseWidthSwitchEstimator`
#     (glitch rejection + hysteresis + consecutive-pulse debounce + signal-loss timeout)
#     -> `RCSwitchReading` (active bool, pulse_us, signal_present).
#   - Configured for TX16S switch SC: ~988 us (-100%) = OFF, ~1500 us (0%) = ON,
#     ~2012 us (+100% overshoot) = stays ON.
"""RC PWM switch input reader for Raspberry Pi 5 GPIO (with PC mock)."""

from __future__ import annotations

import contextlib
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol, Self, runtime_checkable

from pacer.config import CalibrationConfig, RecordSwitchCalibration


# [CLASS] Immutable snapshot of the RC channel pulse width and debounced switch state.
# [FOR PI] Holds one decoded CH6 switch state snapshot.
@dataclass(frozen=True)
class RCSwitchReading:
    """Instantaneous RC PWM channel reading and debounced ON/OFF switch state."""

    active: bool
    pulse_us: float | None
    signal_present: bool
    pulses_total: int
    rejected_pulses: int
    timestamp_s: float


# [CLASS] Thread-safe pulse-width decoder with hysteresis, debounce, and timeout failsafe.
# [FOR PI] Turns rising/falling GPIO edge timestamps into a clean debounced ON/OFF switch state.
class PulseWidthSwitchEstimator:
    """Decodes RC servo PWM pulse widths into a debounced, fail-safe boolean switch."""

    def __init__(
        self,
        cal: RecordSwitchCalibration,
        *,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._cal = cal
        self._clock = clock
        self._lock = threading.Lock()
        self._rising_tick_ns: int | None = None
        self._active = False
        self._last_pulse_us: float | None = None
        self._last_seen_s: float | None = None
        self._pulses_total = 0
        self._rejected_pulses = 0
        self._pending_target: bool | None = None
        self._pending_count = 0

    # [METHOD] Feed a raw GPIO edge (level=1 rising, level=0 falling) with kernel ns timestamp.
    def record_edge(
        self,
        level: int,
        tick_ns: int,
        *,
        seen_at_s: float | None = None,
    ) -> None:
        """Measure high-pulse duration from a rising/falling edge pair."""
        if level == 1:
            with self._lock:
                self._rising_tick_ns = int(tick_ns)
            return

        if level == 0:
            with self._lock:
                start_ns = self._rising_tick_ns
                self._rising_tick_ns = None
            if start_ns is None:
                return
            dt_ns = int(tick_ns) - start_ns
            if dt_ns <= 0:
                return
            self.record_pulse_width_us(dt_ns / 1000.0, seen_at_s=seen_at_s)

    # [METHOD] Feed one measured pulse width in microseconds into the hysteresis/debounce filter.
    def record_pulse_width_us(
        self,
        pulse_us: float,
        *,
        seen_at_s: float | None = None,
    ) -> None:
        """Update switch state from one measured high-pulse width in microseconds."""
        width = float(pulse_us)
        seen = self._clock() if seen_at_s is None else float(seen_at_s)
        cal = self._cal

        with self._lock:
            if width < cal.pwm_min_valid_us or width > cal.pwm_max_valid_us:
                self._rejected_pulses += 1
                return

            self._pulses_total += 1
            self._last_pulse_us = width
            self._last_seen_s = seen

            # Apply hysteresis band: >= on_threshold -> True, <= off_threshold -> False.
            if width >= cal.pwm_on_threshold_us:
                desired = True
            elif width <= cal.pwm_off_threshold_us:
                desired = False
            else:
                desired = self._active

            if desired == self._active:
                self._pending_target = None
                self._pending_count = 0
                return

            if self._pending_target == desired:
                self._pending_count += 1
            else:
                self._pending_target = desired
                self._pending_count = 1

            if self._pending_count >= cal.confirm_pulses:
                self._active = desired
                self._pending_target = None
                self._pending_count = 0

    # [METHOD] Return current switch reading, forcing OFF when RC pulses time out.
    def read(self, now_s: float | None = None) -> RCSwitchReading:
        now = self._clock() if now_s is None else float(now_s)
        with self._lock:
            if (
                self._last_seen_s is None
                or (now - self._last_seen_s) > self._cal.signal_timeout_s
            ):
                # Signal loss resets state to OFF so an active recording stops cleanly.
                self._active = False
                self._pending_target = None
                self._pending_count = 0
                return RCSwitchReading(
                    active=False,
                    pulse_us=None,
                    signal_present=False,
                    pulses_total=self._pulses_total,
                    rejected_pulses=self._rejected_pulses,
                    timestamp_s=now,
                )

            return RCSwitchReading(
                active=self._active,
                pulse_us=self._last_pulse_us,
                signal_present=True,
                pulses_total=self._pulses_total,
                rejected_pulses=self._rejected_pulses,
                timestamp_s=now,
            )

    # [METHOD] Clear accumulated pulse state back to initial idle values.
    def reset(self) -> None:
        with self._lock:
            self._rising_tick_ns = None
            self._active = False
            self._last_pulse_us = None
            self._last_seen_s = None
            self._pulses_total = 0
            self._rejected_pulses = 0
            self._pending_target = None
            self._pending_count = 0


# [CLASS/PROTOCOL] Hardware-agnostic interface shared by LgpioRCSwitch and MockRCSwitch.
# [FOR PI + PC TESTING] Shared interface so real Pi GPIO switch and PC mock are interchangeable.
@runtime_checkable
class RCSwitch(Protocol):
    """Common interface for live GPIO RC switch readers and software mocks."""

    def open(self) -> None: ...

    def read(self) -> RCSwitchReading: ...

    def reset(self) -> None: ...

    def close(self) -> None: ...

    def __enter__(self) -> Self: ...

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None: ...


# [CLASS] Real Pi 5 GPIO both-edge interrupt reader using `lgpio` for FlySky CH6 PWM input.
# [FOR PI] Real Raspberry Pi 5 GPIO interrupt reader for TX16S CH6 via 2 kOhm inline resistor.
class LgpioRCSwitch:
    """Raspberry Pi 5 GPIO both-edge interrupt reader for an RC receiver PWM channel."""

    def __init__(self, cal: CalibrationConfig) -> None:
        self._cal = cal
        self._estimator = PulseWidthSwitchEstimator(cal.record_switch)
        self._lgpio: Any = None
        self._handle: int | None = None
        self._callback: Any = None

    def open(self) -> None:
        if self._handle is not None:
            return
        try:
            import lgpio  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "lgpio is not installed. On Raspberry Pi OS, run "
                "'sudo apt install python3-lgpio' and create the venv with "
                "'python3 -m venv --system-site-packages .venv'."
            ) from exc

        # Try gpiochip4 (Pi 5 RP1 header) first, then fall back to gpiochip0 (older kernels/configs).
        handle: int | None = None
        last_err: Exception | None = None
        for chip_index in (4, 0):
            try:
                handle = lgpio.gpiochip_open(chip_index)
                break
            except Exception as exc:  # noqa: BLE001
                last_err = exc
        if handle is None:
            raise RuntimeError(f"Failed to open Pi GPIO chip (tried 4, 0): {last_err}")

        pin = self._cal.pins.record_switch_gpio_pin
        try:
            # Pull-down keeps the pin cleanly LOW if the CH6 wire is unplugged or receiver is unpowered.
            lgpio.gpio_claim_alert(handle, pin, lgpio.BOTH_EDGES, lgpio.SET_PULL_DOWN)

            def _on_edge(_chip: int, _gpio: int, level: int, tick: int) -> None:
                self._estimator.record_edge(level, tick, seen_at_s=time.monotonic())

            cb = lgpio.callback(handle, pin, lgpio.BOTH_EDGES, _on_edge)
        except Exception:
            lgpio.gpiochip_close(handle)
            raise

        self._lgpio = lgpio
        self._handle = handle
        self._callback = cb

    def read(self) -> RCSwitchReading:
        return self._estimator.read()

    def reset(self) -> None:
        self._estimator.reset()

    def close(self) -> None:
        if self._callback is not None:
            with contextlib.suppress(Exception):
                self._callback.cancel()
            self._callback = None
        if self._handle is not None and self._lgpio is not None:
            with contextlib.suppress(Exception):
                self._lgpio.gpio_free(self._handle, self._cal.pins.record_switch_gpio_pin)
            with contextlib.suppress(Exception):
                self._lgpio.gpiochip_close(self._handle)
            self._handle = None
            self._lgpio = None

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()


# [HELPER] Probe whether the Pi-only `lgpio` Python package can be imported.
def _lgpio_available() -> bool:
    try:
        import lgpio  # type: ignore[import-not-found]  # noqa: F401
    except ImportError:
        return False
    return True


# [FUNCTION] Factory choosing real LgpioRCSwitch on Pi 5, or MockRCSwitch on PC.
# [FOR PI + PC TESTING] Auto-picks LgpioRCSwitch on Pi 5 or MockRCSwitch on Windows PC.
def create_rc_switch(cal: CalibrationConfig, *, mock: bool = False) -> RCSwitch:
    """Create the Pi 5 lgpio RC switch reader when available, else fall back to MockRCSwitch."""
    if mock or not sys.platform.startswith("linux") or not _lgpio_available():
        return MockRCSwitch(cal.record_switch)
    return LgpioRCSwitch(cal)


# === PC-ONLY TESTING MOCK ([FOR PC TESTING]) ===


# [CLASS] Hardware-free RC switch simulator supporting pulse injection or steady pulse width.
# [FOR PC TESTING] Fake CH6 switch backend for Windows unit tests and dry-run bench checks.
class MockRCSwitch:
    """Hardware-free RC switch simulator for Windows tests and dry runs."""

    def __init__(
        self,
        cal: RecordSwitchCalibration,
        *,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._cal = cal
        self._clock = clock
        self._estimator = PulseWidthSwitchEstimator(cal, clock=clock)
        self._is_open = False

    def open(self) -> None:
        self._is_open = True

    # [METHOD] Inject a single measured pulse width (in us) into the estimator.
    def inject_pulse_us(self, pulse_us: float, *, seen_at_s: float | None = None) -> None:
        self._estimator.record_pulse_width_us(pulse_us, seen_at_s=seen_at_s)

    # [METHOD] Convenience helper to inject enough consecutive pulses to confirm a switch position.
    def set_pulse_us(self, pulse_us: float, *, seen_at_s: float | None = None) -> None:
        for _ in range(self._cal.confirm_pulses):
            self._estimator.record_pulse_width_us(pulse_us, seen_at_s=seen_at_s)

    def read(self) -> RCSwitchReading:
        if not self._is_open:
            raise RuntimeError("MockRCSwitch.open() must be called before read().")
        return self._estimator.read()

    def reset(self) -> None:
        self._estimator.reset()

    def close(self) -> None:
        self._is_open = False

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()
