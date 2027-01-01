# [FOR PI] Desk bench test for the FlySky FS-iA10B CH6 record switch wired to Pi 5 GPIO 27.
# Passing --mock uses MockRCSwitch [FOR PC TESTING] on Windows.
#
# Design overview:
#   Auto-selects `LgpioRCSwitch` on Pi 5 (with `lgpio`) or `MockRCSwitch` on PC, then prints
#   a live table of CH6 pulse width (us), signal status, debounced IDLE/RECORD state, and
#   accepted/rejected pulse counts as you flip switch SC on your TX16S.
"""Desk bench-test utility for verifying TX16S CH6 PWM input on Pi 5 GPIO."""

from __future__ import annotations

import argparse
import time
from collections.abc import Sequence
from pathlib import Path

from pacer.config import DEFAULT_CALIBRATION_CONFIG_PATH, load_calibration_config
from pacer.hw import MockRCSwitch, create_rc_switch


# [FUNCTION] Define CLI flags for calibration YAML, duration, poll interval, and mock pulse.
def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bench_rc_switch",
        description="Read live TX16S CH6 PWM pulses and verify IDLE/RECORD switch thresholds.",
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
        default=15.0,
        help="Total duration in seconds (default: 15.0).",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=0.2,
        help="Print interval in seconds (default: 0.2).",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Use MockRCSwitch instead of Pi 5 GPIO interrupts.",
    )
    parser.add_argument(
        "--mock-pulse-us",
        type=float,
        default=1500.0,
        help="Simulated pulse width in microseconds when --mock is set (default: 1500.0).",
    )
    return parser


# [FUNCTION] Open real or mock RC switch reader and poll state at a fixed interval.
def main(argv: Sequence[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    if args.duration <= 0:
        raise ValueError(f"--duration must be > 0, got {args.duration}.")
    if args.interval <= 0:
        raise ValueError(f"--interval must be > 0, got {args.interval}.")

    cal = load_calibration_config(args.calibration)
    rc_switch = create_rc_switch(cal, mock=args.mock)

    rs = cal.record_switch
    print(
        f"RC switch backend: {type(rc_switch).__name__} | "
        f"GPIO {cal.pins.record_switch_gpio_pin} | "
        f"OFF <= {rs.pwm_off_threshold_us} us | ON >= {rs.pwm_on_threshold_us} us | "
        f"confirm {rs.confirm_pulses} pulses | timeout {rs.signal_timeout_s:.2f} s"
    )
    print(f"{'pulse_us':>10}  {'signal':>8}  {'state':>8}  {'pulses':>8}  {'rejected':>8}")

    with rc_switch:
        start = time.monotonic()
        try:
            while True:
                if isinstance(rc_switch, MockRCSwitch):
                    rc_switch.set_pulse_us(args.mock_pulse_us)

                reading = rc_switch.read()
                pulse_str = f"{reading.pulse_us:10.1f}" if reading.pulse_us is not None else f"{'---':>10}"
                signal_str = "OK" if reading.signal_present else "LOST"
                state_str = "RECORD" if reading.active else "IDLE"
                print(
                    f"{pulse_str}  {signal_str:>8}  {state_str:>8}  "
                    f"{reading.pulses_total:8d}  {reading.rejected_pulses:8d}"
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
