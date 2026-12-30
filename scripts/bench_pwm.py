# [FOR PI] Desk bench test for real Pi 5 hardware PWM -> Pololu #2806 mux.
# Passing --mock uses MockPWMOutput [FOR PC TESTING] on Windows.
#
# Design & safety overview:
#   - Uses `with ActuatorController(...)` so PWM always starts at neutral and returns to neutral
#     on normal exit, errors, or Ctrl+C.
#   - Safety interlock: any non-zero normalized throttle or non-neutral raw throttle pulse is
#     refused unless the user explicitly passes `--allow-throttle`.
"""Desk bench-test utility for steering/throttle PWM output."""

from __future__ import annotations

import argparse
import time
from collections.abc import Sequence
from pathlib import Path

from pacer.config import (
    DEFAULT_CALIBRATION_CONFIG_PATH,
    DEFAULT_ROBOT_CONFIG_PATH,
    load_config,
)
from pacer.hw import ActuatorController, create_pwm_output

SAFETY_BANNER = """
====================================================================
SAFETY WARNING: LIFT ALL 4 WHEELS OFF THE GROUND before running!
Keep your RadioMaster TX16S powered on and ready to flip the
Pololu #2806 manual override switch at any time.
====================================================================
""".strip()


# [HELPER] Mode 1: hold center steering and neutral throttle (optionally for a fixed duration).
def _run_neutral(actuator: ActuatorController, duration_s: float | None) -> None:
    if duration_s is None:
        print("Holding neutral PWM (Ctrl+C to stop)...")
    else:
        print(f"Holding neutral PWM for {duration_s:.1f} s...")
    s_us, t_us = actuator.neutral()
    print(f"steer={s_us} us | throttle={t_us} us")
    start = time.monotonic()
    try:
        while duration_s is None or (time.monotonic() - start) < duration_s:
            time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    print(
        f"Stopped at neutral (steer={actuator.last_steering_us} us, "
        f"throttle={actuator.last_throttle_us} us)."
    )


# [HELPER] Mode 2: step steering left/center/right (plus a gentle +0.10 throttle bump if unlocked).
def _run_sweep(actuator: ActuatorController, allow_throttle: bool) -> None:
    steps: list[tuple[str, float, float, float]] = [
        ("center", 0.0, 0.0, 0.5),
        ("left (-0.30)", -0.30, 0.0, 0.5),
        ("center", 0.0, 0.0, 0.5),
        ("right (+0.30)", 0.30, 0.0, 0.5),
        ("center", 0.0, 0.0, 0.5),
    ]
    if allow_throttle:
        steps.extend(
            [
                ("throttle bump (+0.10)", 0.0, 0.10, 0.5),
                ("neutral", 0.0, 0.0, 0.5),
            ]
        )
    else:
        print("Throttle locked to 0.0 (pass --allow-throttle to test a +0.10 bump).")

    for label, steering, throttle, hold_s in steps:
        s_us, t_us = actuator.set_command(steering, throttle)
        print(f"Step {label:<22} -> steer={s_us} us | throttle={t_us} us")
        time.sleep(hold_s)


# [HELPER] Mode 3: REPL prompt for tuning trims (`s`, `t`, `raw`, `n`, `q`) with throttle guard.
def _run_interactive(
    actuator: ActuatorController,
    allow_throttle: bool,
    neutral_throttle_us: int,
) -> None:
    steering = 0.0
    throttle = 0.0
    print(
        "Interactive commands: s <val -1..1> | t <val -1..1> | "
        "raw <steer_us> <throttle_us> | n (neutral) | q (quit)"
    )
    if not allow_throttle:
        print("Throttle commands are blocked (pass --allow-throttle to unlock).")

    try:
        while True:
            raw_line = input("bench_pwm> ").strip()
            if not raw_line:
                continue
            parts = raw_line.split()
            cmd = parts[0].lower()

            if cmd in ("q", "quit", "exit"):
                break
            if cmd == "n":
                steering = 0.0
                throttle = 0.0
                s_us, t_us = actuator.neutral()
                print(f"Neutral -> steer={s_us} us | throttle={t_us} us")
                continue
            if cmd == "s" and len(parts) == 2:
                steering = float(parts[1])
                s_us, t_us = actuator.set_command(steering, throttle)
                print(f"steer={s_us} us | throttle={t_us} us")
                continue
            if cmd == "t" and len(parts) == 2:
                val = float(parts[1])
                # Safety interlock: block non-zero throttle unless --allow-throttle was passed.
                if not allow_throttle and abs(val) > 1e-6:
                    print("Blocked: non-zero throttle requires --allow-throttle.")
                    continue
                throttle = val
                s_us, t_us = actuator.set_command(steering, throttle)
                print(f"steer={s_us} us | throttle={t_us} us")
                continue
            if cmd == "raw" and len(parts) == 3:
                s_req = int(parts[1])
                t_req = int(parts[2])
                # Same safety interlock for raw microsecond commands (must match neutral exactly).
                if not allow_throttle and t_req != neutral_throttle_us:
                    print(
                        f"Blocked: non-neutral throttle ({t_req} != {neutral_throttle_us} us) "
                        "requires --allow-throttle."
                    )
                    continue
                s_us, t_us = actuator.set_raw_pwm_us(s_req, t_req)
                print(f"RAW -> steer={s_us} us | throttle={t_us} us")
                continue

            print("Unrecognized command. Use: s <val>, t <val>, raw <s_us> <t_us>, n, or q.")
    except (KeyboardInterrupt, EOFError):
        print()


# [FUNCTION] Define CLI flags for configs, --mock backend, test mode, and --allow-throttle.
def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bench_pwm",
        description="Safe desk bench test for Pi 5 PWM output.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_ROBOT_CONFIG_PATH,
        help="Path to robot YAML config (default: config/robot.yaml).",
    )
    parser.add_argument(
        "--calibration",
        type=Path,
        default=DEFAULT_CALIBRATION_CONFIG_PATH,
        help="Path to calibration YAML config (default: config/calibration.yaml).",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Use in-memory MockPWMOutput instead of Pi 5 hardware PWM.",
    )
    parser.add_argument(
        "--mode",
        choices=("neutral", "sweep", "interactive"),
        default="sweep",
        help="Bench test mode (default: sweep).",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=None,
        help="Optional duration in seconds (used in neutral mode).",
    )
    parser.add_argument(
        "--allow-throttle",
        action="store_true",
        help="Allow non-zero throttle commands (wheels MUST be lifted off the ground).",
    )
    return parser


# [FUNCTION] Load config, select real or mock PWM backend, and dispatch to the chosen bench mode.
def main(argv: Sequence[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    app_cfg = load_config(args.config, args.calibration)
    pwm_out = create_pwm_output(app_cfg.calibration, mock=args.mock)

    print(SAFETY_BANNER)
    print(f"Backend: {type(pwm_out).__name__} | Mode: {args.mode}")

    # Context manager guarantees neutral PWM on entry and on exit (including Ctrl+C or exceptions).
    with ActuatorController(pwm_out, app_cfg.calibration) as actuator:
        if args.mode == "neutral":
            _run_neutral(actuator, args.duration)
        elif args.mode == "sweep":
            _run_sweep(actuator, allow_throttle=args.allow_throttle)
        else:
            _run_interactive(
                actuator,
                allow_throttle=args.allow_throttle,
                neutral_throttle_us=app_cfg.calibration.throttle.pwm_neutral_us,
            )

    print("PWM bench test exited cleanly with outputs returned to neutral.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
