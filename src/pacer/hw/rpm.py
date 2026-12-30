# Motor RPM speed sensor overview:
#   - [FOR PI]:              SpeedReading, pulses_per_second_to_speed,
#                            PulseSpeedEstimator, LgpioRPMSensor
#   - [FOR PC TESTING]:      MockRPMSensor
#   - [FOR PI + PC TESTING]: RPMSensor, create_rpm_sensor
#
# Design overview:
#   - Physical chain: Hobbywing 86060041 sensor -> Pi 5 GPIO 17 rising-edge interrupt
#     -> `PulseSpeedEstimator` (rolling window + glitch rejection) -> `SpeedReading`
#     (motor RPM, wheel RPM, m/s, mph, and running pace in min/mile).
#   - Because kernel GPIO interrupt timestamps (`tick * 1e-9`) can live on a different clock
#     epoch than Python's `time.monotonic()`, `PulseSpeedEstimator` keeps BOTH:
#       * `timestamp_s` (hardware pulse spacing for accurate frequency calculation)
#       * `seen_at_s`   (monotonic wall time for zero-speed timeout and coast-down decay)
"""Motor RPM sensor input, glitch-filtered speed estimation, and mock sensor."""

from __future__ import annotations

import math
import sys
import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol, Self, runtime_checkable

from pacer.config import CalibrationConfig, VehicleCalibration

MPS_TO_MPH = 2.2369362920544


# [CLASS] Immutable snapshot of instantaneous drivetrain RPM, speed, and running pace.
# [FOR PI] Holds one calculated speed snapshot (pulses, RPM, m/s, mph, and pace).
@dataclass(frozen=True)
class SpeedReading:
    """Instantaneous motor/wheel RPM and ground speed calculated from sensor pulses."""

    pulses_total: int
    pulses_per_second: float
    motor_rpm: float
    wheel_rpm: float
    speed_mps: float
    speed_mph: float
    timestamp_s: float

    # [METHOD] Convert current mph speed into running pace (min/mi), or None when nearly stopped.
    def pace_min_per_mile(self) -> float | None:
        """Return current running pace in minutes per mile, or None when nearly stopped."""
        if self.speed_mph <= 0.1:
            return None
        return 60.0 / self.speed_mph


# [FUNCTION] Convert pulse frequency (Hz) through gear ratio and tire circumference to speed.
# [FOR PI] Converts raw sensor pulses/sec into motor RPM, wheel RPM, m/s, and mph.
def pulses_per_second_to_speed(
    pulses_per_second: float,
    vehicle: VehicleCalibration,
    *,
    pulses_total: int = 0,
    timestamp_s: float = 0.0,
) -> SpeedReading:
    """Convert raw pulse frequency into motor RPM, wheel RPM, m/s, and mph."""
    # Chain: pulses/s -> motor rev/s -> wheel rev/s -> meters/s -> mph.
    pps = max(0.0, float(pulses_per_second))
    motor_rps = pps / vehicle.rpm_pulses_per_motor_rev
    motor_rpm = motor_rps * 60.0
    wheel_rps = motor_rps / vehicle.gear_ratio
    wheel_rpm = wheel_rps * 60.0
    wheel_circumference_m = math.pi * vehicle.tire_diameter_m
    speed_mps = wheel_rps * wheel_circumference_m * vehicle.speed_scale_factor
    speed_mph = speed_mps * MPS_TO_MPH
    return SpeedReading(
        pulses_total=pulses_total,
        pulses_per_second=pps,
        motor_rpm=motor_rpm,
        wheel_rpm=wheel_rpm,
        speed_mps=speed_mps,
        speed_mph=speed_mph,
        timestamp_s=timestamp_s,
    )


# [CLASS] Thread-safe rolling-window pulse-rate estimator with noise rejection and timeout.
# [FOR PI] Rolling-window speed smoother with zero-speed timeout and single-pulse noise rejection.
class PulseSpeedEstimator:
    """Thread-safe rolling-window estimator turning pulse timestamps into smooth speed."""

    def __init__(
        self,
        vehicle: VehicleCalibration,
        *,
        window_s: float = 0.15,
        zero_timeout_s: float = 0.25,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if window_s <= 0:
            raise ValueError(f"window_s must be > 0, got {window_s}.")
        if zero_timeout_s <= 0:
            raise ValueError(f"zero_timeout_s must be > 0, got {zero_timeout_s}.")
        self._vehicle = vehicle
        self._window_s = float(window_s)
        self._zero_timeout_s = float(zero_timeout_s)
        self._clock = clock
        # Retain pulses for 2x the longer window/timeout so low-speed pairs remain available.
        self._retention_s = max(self._window_s, self._zero_timeout_s) * 2.0

        self._lock = threading.Lock()
        self._pulses: deque[float] = deque()
        self._last_seen_s: float | None = None
        self._pulses_total = 0

    # [METHOD] Record one rising-edge pulse timestamp (called from GPIO callback thread or tests).
    def record_pulse(
        self,
        timestamp_s: float | None = None,
        *,
        seen_at_s: float | None = None,
    ) -> None:
        ts = self._clock() if timestamp_s is None else float(timestamp_s)
        seen = ts if seen_at_s is None else float(seen_at_s)
        cutoff = ts - self._retention_s
        with self._lock:
            self._pulses.append(ts)
            self._last_seen_s = seen
            self._pulses_total += 1
            # Keep at least 2 recent timestamps so slow wheel rotation still has an interval to measure.
            while len(self._pulses) > 2 and self._pulses[0] < cutoff:
                self._pulses.popleft()

    # [METHOD] Compute smoothed current speed, handling silence decay and zero-speed timeout.
    def read(self, now_s: float | None = None) -> SpeedReading:
        now = self._clock() if now_s is None else float(now_s)
        with self._lock:
            total = self._pulses_total
            # Return 0.0 if no pulses have arrived or silence exceeded `zero_timeout_s`.
            if (
                not self._pulses
                or self._last_seen_s is None
                or (now - self._last_seen_s) > self._zero_timeout_s
            ):
                return pulses_per_second_to_speed(
                    0.0,
                    self._vehicle,
                    pulses_total=total,
                    timestamp_s=now,
                )

            since_last = now - self._last_seen_s
            # Keep the rolling window on the pulse clock so kernel tick and monotonic epochs don't mix.
            window_start = self._pulses[-1] + max(0.0, since_last) - self._window_s
            recent = [ts for ts in self._pulses if ts >= window_start]
            if (
                len(recent) < 2
                and len(self._pulses) >= 2
                and (self._pulses[-1] - self._pulses[-2]) <= self._zero_timeout_s
            ):
                recent = [self._pulses[-2], self._pulses[-1]]

            # Require at least 2 pulses in-window so a single stray noise spike reports 0.0.
            if len(recent) >= 2:
                dt = recent[-1] - recent[0]
                pps = ((len(recent) - 1) / dt) if dt > 0 else 0.0
            else:
                pps = 0.0

            # Cap speed by `1 / since_last` so reported speed decays smoothly while coasting down.
            if since_last > 0.0:
                pps = min(pps, 1.0 / since_last)

        return pulses_per_second_to_speed(
            pps,
            self._vehicle,
            pulses_total=total,
            timestamp_s=now,
        )

    # [METHOD] Clear buffered pulse timestamps and reset total pulse counter to zero.
    def reset(self) -> None:
        with self._lock:
            self._pulses.clear()
            self._last_seen_s = None
            self._pulses_total = 0


# [CLASS/PROTOCOL] Hardware-agnostic interface shared by LgpioRPMSensor and MockRPMSensor.
# [FOR PI + PC TESTING] Shared interface so real Pi GPIO sensor and PC mock are interchangeable.
@runtime_checkable
class RPMSensor(Protocol):
    """Common interface for live GPIO RPM sensors and software mocks."""

    def open(self) -> None: ...

    def read(self) -> SpeedReading: ...

    def reset(self) -> None: ...

    def close(self) -> None: ...

    def __enter__(self) -> Self: ...

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None: ...


# [CLASS] Real Pi 5 GPIO interrupt driver using `lgpio` rising-edge alerts with debounce.
# [FOR PI] Real Raspberry Pi 5 GPIO interrupt reader for the Hobbywing 86060041 RPM sensor.
class LgpioRPMSensor:
    """Raspberry Pi 5 GPIO rising-edge interrupt reader for the Hobbywing 86060041 sensor."""

    def __init__(self, cal: CalibrationConfig) -> None:
        self._cal = cal
        self._estimator = PulseSpeedEstimator(
            cal.vehicle,
            zero_timeout_s=cal.pins.rpm_zero_timeout_s,
        )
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

        pin = self._cal.pins.rpm_gpio_pin
        debounce_us = self._cal.pins.rpm_debounce_us
        try:
            # Pull-down prevents floating noise when idle; kernel debounce rejects high-frequency glitches.
            lgpio.gpio_claim_alert(handle, pin, lgpio.RISING_EDGE, lgpio.SET_PULL_DOWN)
            lgpio.gpio_set_debounce_micros(handle, pin, debounce_us)

            # `tick` is the kernel edge timestamp in nanoseconds; pair it with monotonic arrival time.
            def _on_edge(_chip: int, _gpio: int, _level: int, tick: int) -> None:
                self._estimator.record_pulse(tick * 1e-9, seen_at_s=time.monotonic())

            cb = lgpio.callback(handle, pin, lgpio.RISING_EDGE, _on_edge)
        except Exception:
            lgpio.gpiochip_close(handle)
            raise

        self._lgpio = lgpio
        self._handle = handle
        self._callback = cb

    def read(self) -> SpeedReading:
        return self._estimator.read()

    def reset(self) -> None:
        self._estimator.reset()

    def close(self) -> None:
        if self._callback is not None:
            try:
                self._callback.cancel()
            except Exception:  # noqa: BLE001
                pass
            self._callback = None
        if self._handle is not None and self._lgpio is not None:
            try:
                self._lgpio.gpio_free(self._handle, self._cal.pins.rpm_gpio_pin)
            except Exception:  # noqa: BLE001
                pass
            try:
                self._lgpio.gpiochip_close(self._handle)
            except Exception:  # noqa: BLE001
                pass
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


# [FUNCTION] Factory choosing real LgpioRPMSensor on Pi 5, or MockRPMSensor on PC.
# [FOR PI + PC TESTING] Auto-picks LgpioRPMSensor on Pi 5 or MockRPMSensor on Windows PC.
def create_rpm_sensor(cal: CalibrationConfig, *, mock: bool = False) -> RPMSensor:
    """Create the Pi 5 lgpio RPM sensor when available, else fall back to MockRPMSensor."""
    if mock or not sys.platform.startswith("linux") or not _lgpio_available():
        return MockRPMSensor(cal.vehicle, zero_timeout_s=cal.pins.rpm_zero_timeout_s)
    return LgpioRPMSensor(cal)


# === PC-ONLY TESTING MOCK ([FOR PC TESTING]) ===


# [HELPER] [FOR PC TESTING] Inverse of pulses_per_second_to_speed; used by MockRPMSensor to simulate a target speed.
def _speed_mps_to_pps(speed_mps: float, vehicle: VehicleCalibration) -> float:
    wheel_circumference_m = math.pi * vehicle.tire_diameter_m
    wheel_rps = max(0.0, float(speed_mps)) / (wheel_circumference_m * vehicle.speed_scale_factor)
    motor_rps = wheel_rps * vehicle.gear_ratio
    return motor_rps * vehicle.rpm_pulses_per_motor_rev


# [CLASS] Hardware-free RPM simulator supporting either steady target speed or manual pulse injection.
# [FOR PC TESTING] Fake speed/pulse generator for Windows tests and dry-run bench checks.
class MockRPMSensor:
    """Hardware-free RPM sensor supporting steady simulated speed or manual pulse injection."""

    def __init__(
        self,
        vehicle: VehicleCalibration,
        *,
        zero_timeout_s: float = 0.25,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._vehicle = vehicle
        self._clock = clock
        self._estimator = PulseSpeedEstimator(
            vehicle,
            zero_timeout_s=zero_timeout_s,
            clock=clock,
        )
        self._sim_pps: float | None = None
        self._sim_pulses_total = 0.0
        self._sim_last_time: float | None = None
        self._is_open = False

    def open(self) -> None:
        self._is_open = True
        self._sim_last_time = self._clock()

    # [METHOD] Switch to steady simulated speed (clears pulse-injection mode).
    def set_speed_mps(self, speed_mps: float) -> None:
        self._sim_pps = _speed_mps_to_pps(speed_mps, self._vehicle)
        self._sim_last_time = self._clock()

    # [METHOD] Convenience wrapper setting steady simulated speed in mph.
    def set_speed_mph(self, speed_mph: float) -> None:
        self.set_speed_mps(max(0.0, float(speed_mph)) / MPS_TO_MPH)

    # [METHOD] Set steady simulated speed directly from motor RPM.
    def set_motor_rpm(self, motor_rpm: float) -> None:
        motor_rps = max(0.0, float(motor_rpm)) / 60.0
        self._sim_pps = motor_rps * self._vehicle.rpm_pulses_per_motor_rev
        self._sim_last_time = self._clock()

    # [METHOD] Switch to pulse-injection mode and record one synthetic edge timestamp.
    def inject_pulse(self, timestamp_s: float | None = None) -> None:
        self._sim_pps = None
        self._estimator.record_pulse(timestamp_s)

    # [METHOD] Return either the PulseSpeedEstimator reading or the steady simulated speed.
    def read(self) -> SpeedReading:
        if not self._is_open:
            raise RuntimeError("MockRPMSensor.open() must be called before read().")
        if self._sim_pps is None:
            return self._estimator.read()

        now = self._clock()
        if self._sim_last_time is not None:
            dt = max(0.0, now - self._sim_last_time)
            self._sim_pulses_total += self._sim_pps * dt
        self._sim_last_time = now
        return pulses_per_second_to_speed(
            self._sim_pps,
            self._vehicle,
            pulses_total=int(self._sim_pulses_total),
            timestamp_s=now,
        )

    def reset(self) -> None:
        self._estimator.reset()
        self._sim_pulses_total = 0.0
        self._sim_last_time = self._clock()

    def close(self) -> None:
        self._is_open = False

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()
