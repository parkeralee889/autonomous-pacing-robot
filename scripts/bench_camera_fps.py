# [FOR PI] Benchmarks the real ELP camera FPS and preprocessing speed on the Pi 5.
# Passing --synthetic runs with SyntheticTrackCamera [FOR PC TESTING].
#
# Design overview:
#   Wraps the camera in `LatestFrameCamera` (matching live driving) and paces the consumer loop
#   at `control.loop_fps` (60 FPS). Uses `time.perf_counter()` to time `preprocess_frame` +
#   `to_model_tensor` so you can confirm preprocessing stays well inside the ~16.7 ms frame budget.
"""Bench benchmark for camera FPS, LatestFrameCamera draining, and preprocessing latency."""

from __future__ import annotations

import argparse
import time
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from pacer.camera import FrameSource, LatestFrameCamera, SyntheticTrackCamera, USBCamera
from pacer.config import (
    DEFAULT_CALIBRATION_CONFIG_PATH,
    DEFAULT_ROBOT_CONFIG_PATH,
    load_config,
)
from pacer.preprocess import preprocess_frame, to_model_tensor


# [FUNCTION] Define CLI flags for config paths, benchmark duration, and --synthetic mode.
def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bench_camera_fps",
        description="Measure live camera capture rate, dropped frames, and preprocessing speed.",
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
        "--duration",
        type=float,
        default=5.0,
        help="Benchmark duration in seconds (default: 5.0).",
    )
    parser.add_argument(
        "--synthetic",
        action="store_true",
        help="Use the fake synthetic track camera instead of a real USB camera.",
    )
    return parser


# [FUNCTION] Run the timed capture + preprocess benchmark and print summary latency stats.
def main(argv: Sequence[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    if args.duration <= 0:
        raise ValueError(f"--duration must be > 0, got {args.duration}.")

    app_cfg = load_config(args.config, args.calibration)
    cam_cfg = app_cfg.robot.camera
    prep_cfg = app_cfg.robot.preprocess
    loop_fps = app_cfg.robot.control.loop_fps
    loop_interval_s = 1.0 / loop_fps

    inner: FrameSource
    if args.synthetic:
        inner = SyntheticTrackCamera(
            width=cam_cfg.capture_width,
            height=cam_cfg.capture_height,
            fps=float(cam_cfg.target_fps),
        )
    else:
        inner = USBCamera(cam_cfg)

    # Always wrap in LatestFrameCamera so stale-frame drop behavior matches the real runtime.
    camera = LatestFrameCamera(inner)
    preprocess_times_ms: list[float] = []
    processed_count = 0

    print(
        f"Benchmarking camera ({'synthetic' if args.synthetic else cam_cfg.device}) "
        f"at target loop {loop_fps} FPS for {args.duration:.1f} s..."
    )

    with camera:
        res_w, res_h = camera.actual_resolution
        cam_fps = camera.actual_fps
        start = time.monotonic()
        next_tick = start
        try:
            while (time.monotonic() - start) < args.duration:
                now = time.monotonic()
                if now < next_tick:
                    time.sleep(next_tick - now)

                packet = camera.read(timeout_s=0.5)
                if packet is None:
                    continue

                # High-resolution monotonic timer for microsecond-accurate preprocessing latency stats.
                t0 = time.perf_counter()
                model_img = preprocess_frame(packet.frame_bgr, prep_cfg)
                _tensor = to_model_tensor(model_img)
                preprocess_times_ms.append((time.perf_counter() - t0) * 1000.0)
                processed_count += 1

                # Advance next target tick, clamping to now to avoid burst catch-up after slow frames.
                next_tick += loop_interval_s
                next_tick = max(next_tick, time.monotonic())
        except KeyboardInterrupt:
            pass

        elapsed_s = max(1e-6, time.monotonic() - start)
        captured = camera.total_captured_frames
        dropped = camera.dropped_frames

    measured_loop_fps = processed_count / elapsed_s
    if preprocess_times_ms:
        arr = np.array(preprocess_times_ms, dtype=np.float64)
        mean_ms = float(arr.mean())
        p95_ms = float(np.percentile(arr, 95))
    else:
        mean_ms = 0.0
        p95_ms = 0.0

    print("--- Camera FPS Benchmark Summary ---")
    print(f"Negotiated camera : {res_w}x{res_h} @ {cam_fps:.1f} FPS")
    print(f"Elapsed           : {elapsed_s:.2f} s")
    print(f"Processed frames  : {processed_count} ({measured_loop_fps:.1f} FPS loop)")
    print(f"Captured frames   : {captured} (dropped stale: {dropped})")
    print(f"Preprocess+tensor : mean {mean_ms:.2f} ms | p95 {p95_ms:.2f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
