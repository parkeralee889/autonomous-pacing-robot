# [FOR PI] Desk bench test for the real Hobbywing 86060041 RPM sensor on Pi 5 GPIO.
# Passing --mock uses MockRPMSensor [FOR PC TESTING] on Windows.
#
# Design overview:
#   Auto-selects `LgpioRPMSensor` on a Pi 5 (with `lgpio` installed) or `MockRPMSensor` on PC,
#   then prints a live table of pulse count, pulse rate, RPM, speed (m/s & mph), and min/mi pace.
"""Desk bench-test utility for reading Hobbywing motor RPM pulses and calculated speed."""

from __future__ import annotations

import argparse
import time
from collections.abc import Sequence
from pathlib import Path

from pacer.config import DEFAULT_CALIBRATION_CONFIG_PATH, load_calibration_config
from pacer.hw import MockRPMSensor, create_rpm_sensor


# [HELPER] Format pace in minutes/mile as `M:SS/mi` (or `--:--/mi` when stopped).
def _format_pace(pace_min_per_mile: float | None) -> str:
    if pace_min_per_mile is None:
        return "--:--/mi"
    total_seconds = round(pace_min_per_mile * 60.0)
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes}:{seconds:02d}/mi"


# [FUNCTION] Define CLI flags for calibration YAML, duration, poll interval, and mock speed.
def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bench_rpm",
        description="Read live RPM pulses and convert to motor RPM, wheel RPM, m/s, mph, and pace.",
    )
    parser.add_argument(
        "--calibration",
        type=Path,
        default=DEFAULT_CALIBRATION_CONFIG_PATH,
        help="Path to calibration YAML config (default: config/calibration.yaml).",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=10.0,
        help="Total duration in seconds (default: 10.0).",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=0.25,
        help="Print interval in seconds (default: 0.25).",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Use MockRPMSensor instead of Pi 5 GPIO interrupts.",
    )
    parser.add_argument(
        "--mock-mph",
        type=float,
        default=10.0,
        help="Simulated ground speed in mph when --mock is set (default: 10.0).",
    )
    return parser


# [FUNCTION] Open real or mock RPM sensor and poll speed readings at a fixed interval.
def main(argv: Sequence[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    if args.duration <= 0:
        raise ValueError(f"--duration must be > 0, got {args.duration}.")
    if args.interval <= 0:
        raise ValueError(f"--interval must be > 0, got {args.interval}.")

    cal = load_calibration_config(args.calibration)
    # Auto-picks LgpioRPMSensor on Pi 5 or MockRPMSensor on PC / when --mock is set.
    sensor = create_rpm_sensor(cal, mock=args.mock)

    print(
        f"RPM sensor backend: {type(sensor).__name__} | "
        f"GPIO {cal.pins.rpm_gpio_pin} | debounce {cal.pins.rpm_debounce_us} us"
    )
    print(f"{'pulses':>8}  {'pps':>7}  {'motor_rpm':>10}  {'wheel_rpm':>10}  {'m/s':>6}  {'mph':>6}  {'pace':>9}")

    with sensor:
        if isinstance(sensor, MockRPMSensor):
            sensor.set_speed_mph(args.mock_mph)

        start = time.monotonic()
        try:
            while True:
                reading = sensor.read()
                pace_str = _format_pace(reading.pace_min_per_mile())
                print(
                    f"{reading.pulses_total:8d}  "
                    f"{reading.pulses_per_second:7.1f}  "
                    f"{reading.motor_rpm:10.0f}  "
                    f"{reading.wheel_rpm:10.1f}  "
                    f"{reading.speed_mps:6.2f}  "
                    f"{reading.speed_mph:6.2f}  "
                    f"{pace_str:>9}"
                )
                elapsed = time.monotonic() - start
                if elapsed >= args.duration:
                    break
                time.sleep(min(args.interval, max(0.0, args.duration - elapsed)))
        except KeyboardInterrupt:
            pass

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
