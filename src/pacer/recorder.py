# [FOR PI] Records real track laps (video + frames.csv + session.json) on the Raspberry Pi 5.
# Passing --synthetic switches the camera to SyntheticTrackCamera [FOR PC TESTING].
#
# Design overview:
#   Each recording creates a self-contained folder under `data/sessions/<timestamp>[_label]/`:
#     - `video.<ext>`  -> raw full-resolution video (never pre-cropped, so you can re-tune
#                         crop/resize later on your PC without re-driving the car).
#     - `frames.csv`   -> per-frame timestamps, `dt_ms` frame gap, plus optional live telemetry.
#     - `session.json` -> summary stats and full snapshots of both YAML configs for provenance.
#   The optional `telemetry_fn` callback leaves a clean hook for future RPM/steering/throttle logging.
"""Session recorder saving raw video, per-frame telemetry CSV, and JSON metadata."""

from __future__ import annotations

import argparse
import csv
import json
import re
import time
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path

import cv2

from pacer.camera import FrameSource, LatestFrameCamera, SyntheticTrackCamera, USBCamera
from pacer.config import (
    DEFAULT_CALIBRATION_CONFIG_PATH,
    DEFAULT_ROBOT_CONFIG_PATH,
    AppConfig,
    load_config,
)
from pacer.hw import RPMSensor, create_rpm_sensor
from pacer.preprocess import compute_crop_box

# Column schema written to frames.csv (telemetry columns stay blank until wired to live sensors).
CSV_HEADER = [
    "frame_index",
    "timestamp_s",
    "dt_ms",
    "rpm",
    "speed_mps",
    "steering_cmd",
    "throttle_cmd",
]


# [HELPER] Build a recorder telemetry callback that logs numeric motor RPM and speed (m/s).
def make_rpm_telemetry_fn(sensor: RPMSensor) -> Callable[[], dict[str, float | int | str]]:
    """Return a telemetry callback supplying raw numeric motor RPM and ground speed (m/s)."""

    def _read() -> dict[str, float | int | str]:
        reading = sensor.read()
        return {
            "rpm": f"{reading.motor_rpm:.1f}",
            "speed_mps": f"{reading.speed_mps:.4f}",
        }

    return _read


# [HELPER] Strip unsafe characters from an optional user label for folder naming.
def _sanitize_label(label: str | None) -> str:
    if not label:
        return ""
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", label.strip()).strip("_")
    return cleaned


# [CLASS] Drives a FrameSource and writes synchronized video, CSV timings, and JSON metadata.
class SessionRecorder:
    """Records video and per-frame metadata into a timestamped folder inside output_dir."""

    def __init__(
        self,
        source: FrameSource,
        app_cfg: AppConfig,
        *,
        output_dir: str | Path | None = None,
        label: str | None = None,
    ) -> None:
        self._source = source
        self._app_cfg = app_cfg
        self._base_output_dir = Path(output_dir or app_cfg.robot.recorder.output_dir)
        self._label = _sanitize_label(label)
        self.session_dir: Path | None = None

    # [HELPER] Create a unique timestamped session directory, appending _1, _2, ... on collision.
    def _create_session_dir(self) -> tuple[str, Path]:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        session_id = f"{stamp}_{self._label}" if self._label else stamp
        candidate = self._base_output_dir / session_id
        suffix = 1
        while candidate.exists():
            session_id = f"{stamp}_{self._label}_{suffix}" if self._label else f"{stamp}_{suffix}"
            candidate = self._base_output_dir / session_id
            suffix += 1
        candidate.mkdir(parents=True, exist_ok=False)
        return session_id, candidate

    # [METHOD] Capture loop writing video frames + CSV rows until stopped or limits are reached.
    def run(
        self,
        *,
        max_frames: int | None = None,
        max_duration_s: float | None = None,
        preview: bool = False,
        telemetry_fn: Callable[[], dict[str, float | int | str]] | None = None,
        stop_requested: Callable[[], bool] | None = None,
    ) -> Path:
        """Record frames until stopped (Ctrl+C, stop_requested, max_frames, max_duration_s, or 'q')."""
        rec_cfg = self._app_cfg.robot.recorder
        prep_cfg = self._app_cfg.robot.preprocess

        session_id, session_dir = self._create_session_dir()
        self.session_dir = session_dir
        video_filename = f"video.{rec_cfg.video_format}"
        video_path = session_dir / video_filename
        csv_path = session_dir / "frames.csv"
        metadata_path = session_dir / "session.json"

        start_wall_utc = datetime.now(UTC).isoformat(timespec="milliseconds")
        start_mono = time.monotonic()
        frame_interval_s = 1.0 / rec_cfg.record_fps

        writer: cv2.VideoWriter | None = None
        frame_count = 0
        raw_resolution: list[int] = [0, 0]
        last_frame_ts: float | None = None

        try:
            with self._source, csv_path.open("w", encoding="utf-8", newline="") as csv_file:
                csv_writer = csv.writer(csv_file)
                csv_writer.writerow(CSV_HEADER)

                width, height = self._source.actual_resolution
                raw_resolution = [width, height]
                fourcc = cv2.VideoWriter_fourcc(*rec_cfg.video_codec)
                writer = cv2.VideoWriter(
                    str(video_path),
                    fourcc,
                    float(rec_cfg.record_fps),
                    (width, height),
                )
                if not writer.isOpened():
                    raise RuntimeError(
                        f"Failed to open VideoWriter for {video_path} with codec "
                        f"{rec_cfg.video_codec!r} at {width}x{height}."
                    )

                next_capture_time = start_mono
                while True:
                    if stop_requested is not None and stop_requested():
                        break
                    if max_frames is not None and frame_count >= max_frames:
                        break
                    elapsed_s = time.monotonic() - start_mono
                    if max_duration_s is not None and elapsed_s >= max_duration_s:
                        break

                    # Pace writes to `record_fps` without stalling the background camera drain thread.
                    now = time.monotonic()
                    if now < next_capture_time:
                        time.sleep(next_capture_time - now)
                        if stop_requested is not None and stop_requested():
                            break

                    packet = self._source.read()
                    if packet is None:
                        break

                    frame = packet.frame_bgr
                    if frame.shape[1] != width or frame.shape[0] != height:
                        frame = cv2.resize(frame, (width, height))

                    writer.write(frame)

                    # Log frame-to-frame interval in milliseconds (blank on frame 0).
                    if last_frame_ts is None:
                        dt_ms_str = ""
                    else:
                        dt_ms = (packet.timestamp_s - last_frame_ts) * 1000.0
                        dt_ms_str = f"{dt_ms:.2f}"
                    last_frame_ts = packet.timestamp_s

                    # Pull live telemetry if provided; otherwise leave columns empty for later tools.
                    telemetry = telemetry_fn() if telemetry_fn is not None else {}
                    csv_writer.writerow(
                        [
                            frame_count,
                            f"{packet.timestamp_s:.6f}",
                            dt_ms_str,
                            telemetry.get("rpm", ""),
                            telemetry.get("speed_mps", ""),
                            telemetry.get("steering_cmd", ""),
                            telemetry.get("throttle_cmd", ""),
                        ]
                    )

                    frame_count += 1
                    # Advance target tick, clamping to now so a slow disk write never causes a burst catch-up.
                    next_capture_time += frame_interval_s
                    next_capture_time = max(next_capture_time, time.monotonic())

                    # Optional live window drawing the active crop boundary (off by default for headless Pi).
                    if preview:
                        crop = compute_crop_box(width, height, prep_cfg)
                        vis = frame.copy()
                        cv2.line(vis, (0, crop.y1), (width - 1, crop.y1), (0, 220, 255), 2)
                        if crop.y2 < height:
                            cv2.line(vis, (0, crop.y2), (width - 1, crop.y2), (0, 220, 255), 2)
                        cv2.putText(
                            vis,
                            f"Crop top {round(prep_cfg.crop_top_fraction * 100)}%  (press q to stop)",
                            (12, max(24, crop.y1 - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.65,
                            (0, 220, 255),
                            2,
                            cv2.LINE_AA,
                        )
                        cv2.imshow("pacer-record preview", vis)
                        key = cv2.waitKey(1) & 0xFF
                        if key in (ord("q"), 27):
                            break
        except KeyboardInterrupt:
            pass
        finally:
            # Always finalize the video container and write session.json, even after Ctrl+C.
            if writer is not None:
                writer.release()
            if preview:
                cv2.destroyAllWindows()

            end_wall_utc = datetime.now(UTC).isoformat(timespec="milliseconds")
            duration_s = max(0.0, time.monotonic() - start_mono)
            measured_fps = (frame_count / duration_s) if duration_s > 0 else 0.0

            metadata = {
                "session_id": session_id,
                "label": self._label,
                "start_time_utc": start_wall_utc,
                "end_time_utc": end_wall_utc,
                "frame_count": frame_count,
                "duration_s": round(duration_s, 4),
                "measured_fps": round(measured_fps, 2),
                "raw_resolution": raw_resolution,
                "camera_actual_fps": round(self._source.actual_fps, 2),
                "video_file": video_filename,
                "robot_config": self._app_cfg.robot.to_dict(),
                "calibration_config": self._app_cfg.calibration.to_dict(),
            }
            if isinstance(self._source, LatestFrameCamera):
                metadata["camera_captured_frames"] = self._source.total_captured_frames
                metadata["camera_dropped_frames"] = self._source.dropped_frames
            with metadata_path.open("w", encoding="utf-8") as meta_file:
                json.dump(metadata, meta_file, indent=2)

        return session_dir


# [FUNCTION] Build the command-line argument parser for `pacer-record`.
def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pacer-record",
        description="Record a raw track session (video + frames.csv + session.json).",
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
        "--label",
        type=str,
        default=None,
        help="Optional short tag appended to the session folder name (e.g. sunny_lap1).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Override recorder.output_dir from robot.yaml.",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=None,
        help="Stop recording after this many seconds.",
    )
    parser.add_argument(
        "--max-frames",
        type=int,
        default=None,
        help="Stop recording after capturing this many frames.",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Show a live preview window with the crop line (off by default for headless Pi).",
    )
    parser.add_argument(
        "--synthetic",
        action="store_true",
        help="Use the fake synthetic track camera instead of a real USB camera.",
    )
    parser.add_argument(
        "--no-rpm",
        action="store_true",
        help="Disable logging motor RPM and ground speed into frames.csv.",
    )
    return parser


# [FUNCTION] CLI entry point choosing USBCamera (or SyntheticTrackCamera) and running SessionRecorder.
def main(argv: Sequence[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    app_cfg = load_config(args.config, args.calibration)
    if args.synthetic:
        # [FOR PC TESTING] Fake camera mode for testing on Windows without a USB camera.
        source: FrameSource = SyntheticTrackCamera(
            width=app_cfg.robot.camera.capture_width,
            height=app_cfg.robot.camera.capture_height,
            fps=float(app_cfg.robot.recorder.record_fps),
        )
    else:
        # [FOR PI] Real USB camera path (wrapped in LatestFrameCamera when enabled in robot.yaml).
        usb_cam = USBCamera(app_cfg.robot.camera)
        source = (
            LatestFrameCamera(usb_cam)
            if app_cfg.robot.camera.use_latest_frame_thread
            else usb_cam
        )

    recorder = SessionRecorder(
        source,
        app_cfg,
        output_dir=args.output_dir,
        label=args.label,
    )

    rpm_sensor: RPMSensor | None = None
    telemetry_fn: Callable[[], dict[str, float | int | str]] | None = None
    if not args.no_rpm:
        try:
            candidate = create_rpm_sensor(app_cfg.calibration, mock=args.synthetic)
            candidate.open()
            rpm_sensor = candidate
            telemetry_fn = make_rpm_telemetry_fn(rpm_sensor)
        except Exception as exc:  # noqa: BLE001
            print(f"Warning: RPM sensor unavailable ({exc}); recording without RPM telemetry.")

    try:
        session_dir = recorder.run(
            max_frames=args.max_frames,
            max_duration_s=args.duration,
            preview=args.preview,
            telemetry_fn=telemetry_fn,
        )
    finally:
        if rpm_sensor is not None:
            rpm_sensor.close()

    print(f"Saved recording session to: {session_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
