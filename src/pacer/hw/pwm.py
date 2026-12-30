# Hardware PWM overview:
#   - [FOR PI]:              clamp, steering_to_pwm_us, throttle_to_pwm_us,
#                            detect_pwm_chip, SysfsPWMOutput, ActuatorController
#   - [FOR PC TESTING]:      MockPWMOutput
#   - [FOR PI + PC TESTING]: PWMOutput, create_pwm_output
#
# Design overview:
#   - Standard RC servos and ESCs expect a 50 Hz signal (20 ms period) whose pulse width
#     (roughly 1000..2000 us, centered at 1500 us) encodes angle or throttle.
#   - On Raspberry Pi 5 we drive the RP1 hardware PWM peripheral via Linux `/sys/class/pwm`
#     instead of software bit-banging so pulses stay jitter-free under heavy AI CPU load.
#   - `ActuatorController` wraps any `PWMOutput` backend as a safety-first context manager
#     that always initializes to neutral and returns to neutral on exit or crash.
"""Hardware PWM output drivers and safe steering/throttle command scaling."""

from __future__ import annotations

import os
import sys
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Protocol, Self, runtime_checkable

from pacer.config import CalibrationConfig, SteeringCalibration, ThrottleCalibration


# [HELPER] Clamp a numeric value into the inclusive bounds [lo, hi].
# [FOR PI] Helper used to keep steering/throttle and PWM pulse values inside safe bounds.
def clamp(value: float, lo: float, hi: float) -> float:
    """Clamp value into the inclusive range [lo, hi]."""
    return max(lo, min(hi, value))


# [FUNCTION] Convert normalized steering [-1 left .. +1 right] into servo PWM microseconds.
# [FOR PI] Core math converting normalized steering (-1..+1) into servo microsecond pulses.
def steering_to_pwm_us(command: float, cal: SteeringCalibration) -> int:
    """Map normalized steering [-1.0 left, +1.0 right] to servo PWM microseconds."""
    cmd = clamp(float(command), -1.0, 1.0)
    if cal.invert:
        cmd = -cmd
    # Interpolate left and right halves separately so off-center trim works asymmetrically.
    if cmd < 0.0:
        pulse = cal.pwm_center_us + cmd * (cal.pwm_center_us - cal.pwm_min_us)
    else:
        pulse = cal.pwm_center_us + cmd * (cal.pwm_max_us - cal.pwm_center_us)
    return round(pulse)


# [FUNCTION] Convert normalized throttle [-1 brake .. 0 neutral .. +1 forward cap] to ESC PWM us.
# [FOR PI] Core math converting normalized throttle (-1..+1) into ESC microsecond pulses with caps.
def throttle_to_pwm_us(command: float, cal: ThrottleCalibration) -> int:
    """Map normalized throttle [-1.0 brake, 0.0 neutral, +1.0 max cap] to ESC microseconds."""
    cmd = clamp(float(command), -1.0, 1.0)
    if abs(cmd) < 1e-6:
        return cal.pwm_neutral_us
    # Forward jumps past the ESC deadband (`pwm_min_forward_us`) and caps at `pwm_max_forward_us`.
    if cmd > 0.0:
        pulse = cal.pwm_min_forward_us + cmd * (cal.pwm_max_forward_us - cal.pwm_min_forward_us)
    else:
        pulse = cal.pwm_neutral_us + cmd * (cal.pwm_neutral_us - cal.pwm_brake_us)
    pulse_us = round(pulse)
    # Mirror pulse width around neutral when the ESC direction is inverted.
    if cal.invert:
        pulse_us = round(clamp(2 * cal.pwm_neutral_us - pulse_us, 1000.0, 2000.0))
    return pulse_us


# [CLASS/PROTOCOL] Minimal hardware-agnostic interface for writing PWM pulse widths by channel.
# [FOR PI + PC TESTING] Shared interface so real Pi PWM and the fake PC mock are interchangeable.
@runtime_checkable
class PWMOutput(Protocol):
    """Low-level interface for outputting microsecond PWM pulses by channel."""

    def open(self) -> None: ...

    def set_pulse_us(self, channel: int, pulse_us: int) -> None: ...

    def close(self) -> None: ...

    def __enter__(self) -> Self: ...

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None: ...


# [FUNCTION] Auto-detect the Raspberry Pi 5 RP1 PWM chip (identified by having 4 channels).
# [FOR PI] Finds the Raspberry Pi 5 RP1 4-channel pwmchip index under /sys/class/pwm.
def detect_pwm_chip(sysfs_root: Path = Path("/sys/class/pwm")) -> int:
    """Find the Raspberry Pi 5 RP1 4-channel pwmchip index under sysfs."""
    if not sysfs_root.exists():
        raise FileNotFoundError(f"PWM sysfs directory not found: {sysfs_root}")

    chips: list[tuple[int, Path]] = []
    for entry in sysfs_root.iterdir():
        name = entry.name
        if name.startswith("pwmchip") and name[7:].isdigit():
            chips.append((int(name[7:]), entry))

    if not chips:
        raise FileNotFoundError(f"No pwmchip* devices found under {sysfs_root}")

    # The Pi 5 RP1 PWM controller exposes 4 channels (`npwm == "4"`); prefer it over other chips.
    chips.sort(key=lambda item: item[0])
    for idx, chip_dir in chips:
        npwm_file = chip_dir / "npwm"
        if npwm_file.exists():
            try:
                if npwm_file.read_text(encoding="utf-8").strip() == "4":
                    return idx
            except OSError:
                continue

    return chips[0][0]


# [CLASS] Hardware PWM driver writing period/duty_cycle/enable files under Linux sysfs.
# [FOR PI] Real Raspberry Pi 5 hardware PWM driver writing jitter-free pulses via /sys/class/pwm.
class SysfsPWMOutput:
    """Linux sysfs hardware PWM backend targeting the Raspberry Pi 5 RP1 PWM channels."""

    def __init__(
        self,
        channels: Sequence[int],
        *,
        chip: int | str = "auto",
        frequency_hz: int = 50,
        initial_pulse_us: dict[int, int] | None = None,
        sysfs_root: Path = Path("/sys/class/pwm"),
    ) -> None:
        if frequency_hz <= 0:
            raise ValueError(f"frequency_hz must be > 0, got {frequency_hz}.")
        self._channels = tuple(channels)
        self._chip_setting = chip
        self._resolved_chip: int | None = None
        self._frequency_hz = frequency_hz
        # Linux sysfs PWM expects period and duty_cycle in nanoseconds (1 us = 1000 ns).
        self._period_ns = round(1_000_000_000 / frequency_hz)
        self._initial_pulse_us = dict(initial_pulse_us or {})
        self._sysfs_root = Path(sysfs_root)
        self._channel_dirs: dict[int, Path] = {}
        self._is_open = False

    @property
    def resolved_chip(self) -> int | None:
        return self._resolved_chip

    # [METHOD] Export requested PWM channels, wait for udev permissions, and enable at safe initial pulse.
    def open(self) -> None:
        if self._is_open:
            return

        if self._chip_setting == "auto":
            chip_index = detect_pwm_chip(self._sysfs_root)
        else:
            chip_index = int(self._chip_setting)

        chip_dir = self._sysfs_root / f"pwmchip{chip_index}"
        if not chip_dir.exists():
            raise FileNotFoundError(f"PWM chip directory not found: {chip_dir}")

        self._resolved_chip = chip_index
        self._channel_dirs = {}

        for ch in self._channels:
            channel_dir = chip_dir / f"pwm{ch}"
            control_files = (
                channel_dir / "period",
                channel_dir / "duty_cycle",
                channel_dir / "enable",
            )
            if not channel_dir.exists():
                (chip_dir / "export").write_text(f"{ch}\n", encoding="utf-8")
                # After exporting, udev takes a few ms to grant gpio group write permissions.
                deadline = time.monotonic() + 1.0
                while not all(f.exists() and os.access(f, os.W_OK) for f in control_files):
                    if time.monotonic() >= deadline:
                        raise TimeoutError(
                            f"Timed out waiting for sysfs PWM channel {channel_dir} "
                            "to become writable (udev gpio permissions)."
                        )
                    time.sleep(0.01)

            # Disable briefly before updating period so the kernel never rejects an invalid duty/period pair.
            try:
                (channel_dir / "enable").write_text("0\n", encoding="utf-8")
            except OSError:
                pass

            (channel_dir / "period").write_text(f"{self._period_ns}\n", encoding="utf-8")
            init_us = self._initial_pulse_us.get(ch, 1500)
            init_ns = round(clamp(init_us, 500.0, 2500.0)) * 1000
            (channel_dir / "duty_cycle").write_text(f"{init_ns}\n", encoding="utf-8")
            (channel_dir / "enable").write_text("1\n", encoding="utf-8")
            self._channel_dirs[ch] = channel_dir

        self._is_open = True

    # [METHOD] Update one open channel's pulse width in microseconds (clamped to 500..2500 us).
    def set_pulse_us(self, channel: int, pulse_us: int) -> None:
        if not self._is_open:
            raise RuntimeError("SysfsPWMOutput.open() must be called before set_pulse_us().")
        channel_dir = self._channel_dirs.get(channel)
        if channel_dir is None:
            raise ValueError(f"PWM channel {channel} is not open.")
        clamped_us = round(clamp(pulse_us, 500.0, 2500.0))
        (channel_dir / "duty_cycle").write_text(f"{clamped_us * 1000}\n", encoding="utf-8")

    # [METHOD] Return channels to initial safe pulse, hold ~3 PWM frames, then disable output.
    def close(self) -> None:
        if not self._is_open:
            return
        for ch, channel_dir in self._channel_dirs.items():
            safe_us = round(clamp(self._initial_pulse_us.get(ch, 1500), 500.0, 2500.0))
            try:
                (channel_dir / "duty_cycle").write_text(f"{safe_us * 1000}\n", encoding="utf-8")
            except OSError:
                pass
        # Hold neutral for a few PWM frames (~60 ms at 50 Hz) so the ESC/servo sees it before disable.
        time.sleep(3.0 / self._frequency_hz)
        for channel_dir in self._channel_dirs.values():
            try:
                (channel_dir / "enable").write_text("0\n", encoding="utf-8")
            except OSError:
                pass
        self._channel_dirs = {}
        self._is_open = False

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()


# [CLASS] High-level safety wrapper translating normalized [-1..+1] commands into calibrated PWM.
# [FOR PI] Safe steering/throttle controller that always starts and exits at neutral PWM.
class ActuatorController:
    """High-level steering/throttle interface backed by any PWMOutput."""

    def __init__(self, output: PWMOutput, cal: CalibrationConfig) -> None:
        self._output = output
        self._cal = cal
        self._is_open = False
        self._last_steering_us: int = cal.steering.pwm_center_us
        self._last_throttle_us: int = cal.throttle.pwm_neutral_us

    @property
    def last_steering_us(self) -> int:
        return self._last_steering_us

    @property
    def last_throttle_us(self) -> int:
        return self._last_throttle_us

    # [METHOD] Open the PWM backend and immediately command center steering + neutral throttle.
    def open(self) -> None:
        if self._is_open:
            return
        self._output.open()
        self._is_open = True
        self.neutral()

    # [METHOD] Scale and send a normalized steering command [-1.0 left .. +1.0 right].
    def set_steering(self, command: float) -> int:
        if not self._is_open:
            raise RuntimeError("ActuatorController.open() must be called first.")
        pulse_us = steering_to_pwm_us(command, self._cal.steering)
        self._output.set_pulse_us(self._cal.pins.steering_pwm_channel, pulse_us)
        self._last_steering_us = pulse_us
        return pulse_us

    # [METHOD] Scale and send a normalized throttle command [-1.0 brake .. +1.0 forward cap].
    def set_throttle(self, command: float) -> int:
        if not self._is_open:
            raise RuntimeError("ActuatorController.open() must be called first.")
        pulse_us = throttle_to_pwm_us(command, self._cal.throttle)
        self._output.set_pulse_us(self._cal.pins.throttle_pwm_channel, pulse_us)
        self._last_throttle_us = pulse_us
        return pulse_us

    # [METHOD] Convenience method to update both steering and throttle together.
    def set_command(self, steering: float, throttle: float) -> tuple[int, int]:
        steer_us = self.set_steering(steering)
        throt_us = self.set_throttle(throttle)
        return (steer_us, throt_us)

    # [METHOD] Send raw microsecond pulses directly (clamped to 800..2200 us) for desk calibration.
    def set_raw_pwm_us(self, steering_us: int, throttle_us: int) -> tuple[int, int]:
        """Write clamped microsecond pulses directly (intended for desk calibration)."""
        if not self._is_open:
            raise RuntimeError("ActuatorController.open() must be called first.")
        s_us = round(clamp(float(steering_us), 800.0, 2200.0))
        t_us = round(clamp(float(throttle_us), 800.0, 2200.0))
        self._output.set_pulse_us(self._cal.pins.steering_pwm_channel, s_us)
        self._output.set_pulse_us(self._cal.pins.throttle_pwm_channel, t_us)
        self._last_steering_us = s_us
        self._last_throttle_us = t_us
        return (s_us, t_us)

    # [METHOD] Force steering to center trim and throttle to neutral pulse.
    def neutral(self) -> tuple[int, int]:
        """Force steering to center and throttle to neutral."""
        if not self._is_open:
            raise RuntimeError("ActuatorController.open() must be called first.")
        s_us = self._cal.steering.pwm_center_us
        t_us = self._cal.throttle.pwm_neutral_us
        self._output.set_pulse_us(self._cal.pins.steering_pwm_channel, s_us)
        self._output.set_pulse_us(self._cal.pins.throttle_pwm_channel, t_us)
        self._last_steering_us = s_us
        self._last_throttle_us = t_us
        return (s_us, t_us)

    # [METHOD] Always command neutral before closing the backend, even if an error occurred.
    def close(self) -> None:
        if not self._is_open:
            return
        try:
            self.neutral()
        finally:
            self._output.close()
            self._is_open = False

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()


# [FUNCTION] Factory choosing real Pi 5 sysfs PWM when available, or MockPWMOutput on PC.
# [FOR PI + PC TESTING] Auto-picks SysfsPWMOutput on Pi 5 or MockPWMOutput on Windows PC.
def create_pwm_output(cal: CalibrationConfig, *, mock: bool = False) -> PWMOutput:
    """Create the Pi 5 sysfs PWM output when available, else fall back to MockPWMOutput."""
    if mock or not sys.platform.startswith("linux") or not Path("/sys/class/pwm").exists():
        return MockPWMOutput()

    pins = cal.pins
    return SysfsPWMOutput(
        channels=(pins.steering_pwm_channel, pins.throttle_pwm_channel),
        chip=pins.pwm_chip,
        frequency_hz=pins.pwm_frequency_hz,
        initial_pulse_us={
            pins.steering_pwm_channel: cal.steering.pwm_center_us,
            pins.throttle_pwm_channel: cal.throttle.pwm_neutral_us,
        },
    )


# === PC-ONLY TESTING MOCK ([FOR PC TESTING]) ===


# [CLASS] In-memory PWM recorder used for unit tests and hardware-free Windows dry runs.
# [FOR PC TESTING] Fake in-memory PWM backend for Windows tests and dry-run bench checks.
class MockPWMOutput:
    """In-memory PWM backend for Windows development, unit tests, and dry-run bench checks."""

    def __init__(self) -> None:
        self._is_open = False
        self.last_pulse_us: dict[int, int] = {}
        self.history: list[tuple[float, int, int]] = []

    def open(self) -> None:
        self._is_open = True

    def set_pulse_us(self, channel: int, pulse_us: int) -> None:
        if not self._is_open:
            raise RuntimeError("MockPWMOutput.open() must be called before set_pulse_us().")
        pulse = int(pulse_us)
        self.last_pulse_us[channel] = pulse
        self.history.append((time.monotonic(), channel, pulse))

    def close(self) -> None:
        self._is_open = False

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()
