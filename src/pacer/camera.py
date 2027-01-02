# Camera sources overview:
#   - [FOR PI + PC TESTING]: FramePacket, FrameSource
#   - [FOR PI]:              USBCamera, LatestFrameCamera
#   - [FOR PC TESTING]:      VideoFileSource, SyntheticTrackCamera
#
# Design overview:
#   - `FrameSource` is a Python `Protocol` (structural interface). Any class implementing
#     `open`, `read`, `close`, context-manager methods, and resolution/FPS properties can be
#     plugged into `SessionRecorder`, benchmarks, or the future live loop without subclassing.
#   - Because the camera runs faster (90 FPS) than the AI loop (60 FPS) or recorder (30 FPS),
#     `LatestFrameCamera` continuously drains the driver buffer on a background thread and
#     keeps only the newest frame — trading skipped stale frames for minimum latency.
"""Camera capture abstractions, video file replay source, and synthetic track camera."""

from __future__ import annotations

import csv
import logging
import math
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol, Self, runtime_checkable

import cv2
import numpy as np

from pacer.config import CameraConfig

LOGGER = logging.getLogger("pacer.camera")

# V4L2 menu integers for UVC `power_line_frequency` (0x00980918).
V4L2_POWER_LINE_FREQUENCY_MAP: dict[str, int] = {
    "disabled": 0,
    "50hz": 1,
    "60hz": 2,
}


# [HELPER] Apply UVC power_line_frequency on Linux via v4l2-ctl (non-fatal if unavailable).
def apply_v4l2_power_line_frequency(device: int | str, setting: str) -> bool:
    """Set V4L2 power_line_frequency on Linux; returns True if v4l2-ctl succeeded."""
    key = setting.lower()
    if key not in V4L2_POWER_LINE_FREQUENCY_MAP:
        raise ValueError(
            f"Unsupported power_line_frequency {setting!r}; expected 'disabled', '50hz', or '60hz'."
        )
    if not sys.platform.startswith("linux"):
        return False

    dev_path = f"/dev/video{device}" if isinstance(device, int) else str(device)
    value = V4L2_POWER_LINE_FREQUENCY_MAP[key]
    try:
        result = subprocess.run(
            ["v4l2-ctl", "-d", dev_path, "-c", f"power_line_frequency={value}"],
            check=False,
            capture_output=True,
            text=True,
            timeout=2.0,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError) as exc:
        LOGGER.warning("Could not set power_line_frequency=%s on %s: %s", key, dev_path, exc)
        return False

    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        LOGGER.warning(
            "v4l2-ctl failed setting power_line_frequency=%s on %s: %s",
            key,
            dev_path,
            detail or f"exit {result.returncode}",
        )
        return False
    return True


# [HELPER] Format current UTC wall-clock time as an ISO-8601 string with millisecond precision.
def _utc_now_iso() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


# [CLASS] Immutable container bundling one raw BGR image with sequence and timing metadata.
# [FOR PI + PC TESTING] Shared frame container holding one image + timestamps.
@dataclass(frozen=True)
class FramePacket:
    """Single camera frame bundled with timing metadata."""

    frame_bgr: np.ndarray
    frame_index: int
    timestamp_s: float
    wall_time_iso: str


# [CLASS/PROTOCOL] Structural interface shared by live USB cameras, video files, and mocks.
# [FOR PI + PC TESTING] Shared interface so live Pi camera, video files, and fake camera plug in the same way.
@runtime_checkable
class FrameSource(Protocol):
    """Common interface implemented by live cameras, video files, and synthetic sources."""

    @property
    def actual_resolution(self) -> tuple[int, int]: ...

    @property
    def actual_fps(self) -> float: ...

    def open(self) -> None: ...

    def read(self) -> FramePacket | None: ...

    def close(self) -> None: ...

    def __enter__(self) -> Self: ...

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None: ...


# [CLASS] Live UVC camera capture wrapper using OpenCV (ELP AR0234 on Pi 5 or webcam on PC).
# [FOR PI] Reads live video from the real ELP global-shutter USB camera on the car (or a webcam).
class USBCamera:
    """Live USB UVC camera capture backed by OpenCV (ELP AR0234 on Pi 5 or webcam on PC)."""

    def __init__(self, cfg: CameraConfig) -> None:
        self._cfg = cfg
        self._cap: cv2.VideoCapture | None = None
        self._actual_resolution: tuple[int, int] = (cfg.capture_width, cfg.capture_height)
        self._actual_fps: float = float(cfg.target_fps)
        self._frame_index = 0
        self._start_time = 0.0

    @property
    def actual_resolution(self) -> tuple[int, int]:
        return self._actual_resolution

    @property
    def actual_fps(self) -> float:
        return self._actual_fps

    # [METHOD] Open the USB device with the best OS-specific backend and apply capture settings.
    def open(self) -> None:
        if self._cap is not None:
            return

        # Pick V4L2 on Linux (Pi 5) and DirectShow on Windows so codec/FPS properties are respected.
        if sys.platform.startswith("linux"):
            backend = cv2.CAP_V4L2
        elif sys.platform == "win32":
            backend = cv2.CAP_DSHOW
        else:
            backend = cv2.CAP_ANY

        cap = cv2.VideoCapture(self._cfg.device, backend)
        # Fall back to OpenCV's default backend if the preferred backend fails to open the device.
        if not cap.isOpened() and backend != cv2.CAP_ANY:
            cap.release()
            cap = cv2.VideoCapture(self._cfg.device)

        if not cap.isOpened():
            cap.release()
            raise RuntimeError(f"Failed to open USB camera device {self._cfg.device!r}.")

        # Request MJPG, target resolution/FPS, and a tiny driver buffer (1) to minimize frame lag.
        fourcc = cv2.VideoWriter_fourcc(*self._cfg.fourcc)
        cap.set(cv2.CAP_PROP_FOURCC, fourcc)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, float(self._cfg.capture_width))
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, float(self._cfg.capture_height))
        cap.set(cv2.CAP_PROP_FPS, float(self._cfg.target_fps))
        cap.set(cv2.CAP_PROP_BUFFERSIZE, float(self._cfg.buffer_size))
        apply_v4l2_power_line_frequency(self._cfg.device, self._cfg.power_line_frequency)

        # Read back what the camera actually negotiated (drivers may silently clamp requests).
        width = round(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or self._cfg.capture_width
        height = round(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or self._cfg.capture_height
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        self._actual_resolution = (width, height)
        self._actual_fps = fps if fps > 0 else float(self._cfg.target_fps)
        self._cap = cap
        self._frame_index = 0
        self._start_time = time.monotonic()

    # [METHOD] Pull the next frame from OpenCV and stamp it with monotonic elapsed time.
    def read(self) -> FramePacket | None:
        if self._cap is None:
            raise RuntimeError("USBCamera.open() must be called before read().")
        ok, frame = self._cap.read()
        if not ok or frame is None:
            return None
        packet = FramePacket(
            frame_bgr=frame,
            frame_index=self._frame_index,
            timestamp_s=time.monotonic() - self._start_time,
            wall_time_iso=_utc_now_iso(),
        )
        self._frame_index += 1
        return packet

    # [METHOD] Release the underlying OpenCV capture handle if open.
    def close(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()


# [CLASS] Background-thread wrapper that drains a fast camera and keeps only the newest frame.
# [FOR PI] Background reader thread that drains the 90 FPS camera and keeps only the newest frame
# so the 60 FPS AI loop never lags behind on old queued images.
class LatestFrameCamera:
    """Background-thread wrapper that drains a fast camera and keeps only the newest frame."""

    def __init__(self, source: FrameSource, *, read_timeout_s: float = 1.0) -> None:
        if read_timeout_s <= 0:
            raise ValueError(f"read_timeout_s must be > 0, got {read_timeout_s}.")
        self._source = source
        self._read_timeout_s = float(read_timeout_s)
        self._condition = threading.Condition()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._is_open = False
        self._eof = False
        self._error: BaseException | None = None
        self._latest: FramePacket | None = None
        # Sequence counters let `read()` know whether a truly newer frame arrived since last read.
        self._latest_seq = 0
        self._last_delivered_seq = 0
        self._total_captured = 0
        self._dropped_frames = 0

    @property
    def actual_resolution(self) -> tuple[int, int]:
        return self._source.actual_resolution

    @property
    def actual_fps(self) -> float:
        return self._source.actual_fps

    @property
    def total_captured_frames(self) -> int:
        with self._condition:
            return self._total_captured

    @property
    def dropped_frames(self) -> int:
        with self._condition:
            return self._dropped_frames

    # [METHOD] Open the wrapped FrameSource and start the daemon reader thread.
    def open(self) -> None:
        if self._is_open:
            return
        self._source.open()
        with self._condition:
            self._stop_event.clear()
            self._eof = False
            self._error = None
            self._latest = None
            self._latest_seq = 0
            self._last_delivered_seq = 0
            self._total_captured = 0
            self._dropped_frames = 0
            self._is_open = True
        self._thread = threading.Thread(
            name="pacer-camera-reader",
            target=self._capture_loop,
            daemon=True,
        )
        self._thread.start()

    # [HELPER] Tight background loop draining frames and overwriting `_latest` under lock.
    def _capture_loop(self) -> None:
        try:
            while not self._stop_event.is_set():
                packet = self._source.read()
                if packet is None:
                    with self._condition:
                        self._eof = True
                        self._condition.notify_all()
                    break
                with self._condition:
                    # If the consumer has not picked up the previous frame yet, count it as dropped.
                    if self._latest is not None and self._latest_seq > self._last_delivered_seq:
                        self._dropped_frames += 1
                    self._latest = packet
                    self._latest_seq += 1
                    self._total_captured += 1
                    self._condition.notify_all()
        # Capture any background exception so it can be re-raised cleanly on the caller's thread.
        except BaseException as exc:
            with self._condition:
                self._error = exc
                self._eof = True
                self._condition.notify_all()

    # [METHOD] Return the newest frame (optionally blocking until a fresher one arrives).
    def read(
        self,
        timeout_s: float | None = None,
        *,
        wait_for_new: bool = True,
    ) -> FramePacket | None:
        if not self._is_open:
            raise RuntimeError("LatestFrameCamera.open() must be called before read().")
        timeout = self._read_timeout_s if timeout_s is None else timeout_s
        deadline = time.monotonic() + timeout
        with self._condition:
            if wait_for_new:
                while (
                    self._latest_seq == self._last_delivered_seq
                    and not self._eof
                    and not self._stop_event.is_set()
                ):
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        break
                    self._condition.wait(timeout=remaining)
            if self._error is not None:
                raise self._error
            if self._latest is None or (
                wait_for_new and self._latest_seq == self._last_delivered_seq
            ):
                return None
            self._last_delivered_seq = self._latest_seq
            return self._latest

    # [METHOD] Signal the reader thread to stop, join briefly, and close the wrapped camera.
    def close(self) -> None:
        self._stop_event.set()
        with self._condition:
            self._condition.notify_all()
        thread = self._thread
        if thread is not None and thread is not threading.current_thread() and thread.is_alive():
            thread.join(timeout=2.0)
        self._thread = None
        if self._is_open:
            self._source.close()
            self._is_open = False

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()


# === PC-ONLY TESTING / REPLAY SOURCES ([FOR PC TESTING]) ===


# [CLASS] Seekable reader for recorded session videos, optionally paired with frames.csv timings.
# [FOR PC TESTING] Plays back recorded track video files on your PC for replay and testing.
class VideoFileSource:
    """Sequential or seekable reader for recorded track videos (with optional frames.csv)."""

    def __init__(self, video_path: str | Path, frames_csv_path: str | Path | None = None) -> None:
        self._video_path = Path(video_path)
        self._frames_csv_path = Path(frames_csv_path) if frames_csv_path else None
        self._cap: cv2.VideoCapture | None = None
        self._actual_resolution: tuple[int, int] = (0, 0)
        self._actual_fps: float = 0.0
        self._frame_count: int = 0
        self._frame_index: int = 0
        self._timestamps_s: list[float] = []
        self._dt_ms_list: list[float | None] = []

    @property
    def video_path(self) -> Path:
        return self._video_path

    @property
    def actual_resolution(self) -> tuple[int, int]:
        return self._actual_resolution

    @property
    def actual_fps(self) -> float:
        return self._actual_fps

    @property
    def frame_count(self) -> int:
        return self._frame_count

    def get_dt_ms(self, frame_index: int) -> float | None:
        if 0 <= frame_index < len(self._dt_ms_list):
            return self._dt_ms_list[frame_index]
        return None

    # [METHOD] Open the video file, inspect resolution/FPS/length, and load frames.csv if present.
    def open(self) -> None:
        if self._cap is not None:
            return
        if not self._video_path.exists():
            raise FileNotFoundError(f"Video file not found: {self._video_path}")

        cap = cv2.VideoCapture(str(self._video_path))
        if not cap.isOpened():
            cap.release()
            raise RuntimeError(f"Failed to open video file: {self._video_path}")

        width = round(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = round(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        count = round(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        self._cap = cap
        self._actual_resolution = (width, height)
        self._actual_fps = fps if fps > 0 else 30.0
        self._frame_count = max(0, count)
        self._frame_index = 0
        self._load_frames_csv()

    # [HELPER] Load recorded per-frame timestamps and dt_ms gaps from sibling frames.csv if present.
    def _load_frames_csv(self) -> None:
        self._timestamps_s = []
        self._dt_ms_list = []
        # Default to `frames.csv` next to the video when no explicit path is provided.
        csv_path = self._frames_csv_path or (self._video_path.parent / "frames.csv")
        if not csv_path.exists():
            return
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                ts_raw = row.get("timestamp_s")
                dt_raw = row.get("dt_ms")
                if ts_raw is not None and ts_raw != "":
                    self._timestamps_s.append(float(ts_raw))
                else:
                    self._timestamps_s.append(0.0)
                if dt_raw is not None and dt_raw != "":
                    self._dt_ms_list.append(float(dt_raw))
                else:
                    self._dt_ms_list.append(None)

    # [METHOD] Jump the video reader to a clamped frame index for scrubbing/stepping replay.
    def seek(self, frame_index: int) -> None:
        if self._cap is None:
            raise RuntimeError("VideoFileSource.open() must be called before seek().")
        clamped = max(0, frame_index)
        if self._frame_count > 0:
            clamped = min(clamped, self._frame_count - 1)
        self._cap.set(cv2.CAP_PROP_POS_FRAMES, float(clamped))
        self._frame_index = clamped

    # [METHOD] Decode the next video frame using CSV timestamps when available, else idx / fps.
    def read(self) -> FramePacket | None:
        if self._cap is None:
            raise RuntimeError("VideoFileSource.open() must be called before read().")
        ok, frame = self._cap.read()
        if not ok or frame is None:
            return None

        idx = self._frame_index
        if idx < len(self._timestamps_s):
            timestamp_s = self._timestamps_s[idx]
        else:
            timestamp_s = idx / self._actual_fps if self._actual_fps > 0 else 0.0

        self._frame_index += 1
        return FramePacket(
            frame_bgr=frame,
            frame_index=idx,
            timestamp_s=timestamp_s,
            wall_time_iso=_utc_now_iso(),
        )

    # [METHOD] Release the OpenCV video file handle.
    def close(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()


# [CLASS] Hardware-free procedural camera generating a curving brick-red track oval.
# [FOR PC TESTING] Fake track video generator so you can test recording/replay without hardware.
class SyntheticTrackCamera:
    """Hardware-free fake camera that draws a curving 400 m track lane stripe."""

    def __init__(self, width: int = 1280, height: int = 720, fps: float = 30.0) -> None:
        if width <= 0 or height <= 0:
            raise ValueError(f"Synthetic camera size must be positive, got {width}x{height}.")
        if fps <= 0:
            raise ValueError(f"Synthetic camera fps must be > 0, got {fps}.")
        self._width = width
        self._height = height
        self._fps = float(fps)
        self._frame_index = 0
        self._is_open = False
        self._start_time = 0.0

    @property
    def actual_resolution(self) -> tuple[int, int]:
        return (self._width, self._height)

    @property
    def actual_fps(self) -> float:
        return self._fps

    # [METHOD] Initialize the synthetic generator and reset frame counter to 0.
    def open(self) -> None:
        self._is_open = True
        self._frame_index = 0
        self._start_time = time.monotonic()

    # [METHOD] Render and return the next synthetic frame with ideal constant 1/fps timestamps.
    def read(self) -> FramePacket | None:
        if not self._is_open:
            raise RuntimeError("SyntheticTrackCamera.open() must be called before read().")
        frame = self._render_frame(self._frame_index)
        packet = FramePacket(
            frame_bgr=frame,
            frame_index=self._frame_index,
            timestamp_s=self._frame_index / self._fps,
            wall_time_iso=_utc_now_iso(),
        )
        self._frame_index += 1
        return packet

    # [HELPER] Paint sky gradient, treeline, track surface, and perspective-scaled lane stripes.
    def _render_frame(self, idx: int) -> np.ndarray:
        w, h = self._width, self._height
        frame = np.empty((h, w, 3), dtype=np.uint8)
        # Match the default 35% top crop boundary so the synthetic horizon sits right on the line.
        horizon_y = round(h * 0.35)

        # Sky gradient (BGR)
        sky_top = np.array([210, 165, 110], dtype=np.float32)
        sky_bot = np.array([235, 220, 195], dtype=np.float32)
        t_sky = np.linspace(0.0, 1.0, max(1, horizon_y), dtype=np.float32)[:, None]
        sky_rows = (sky_top * (1.0 - t_sky) + sky_bot * t_sky).astype(np.uint8)
        frame[:horizon_y, :, :] = sky_rows[:, None, :]

        # Simple dark-green treeline/infield band just above the horizon
        band_h = max(4, int(h * 0.04))
        frame[max(0, horizon_y - band_h) : horizon_y, :] = (65, 95, 65)

        # Brick-red running track surface (BGR) with slight depth shading
        ground_h = h - horizon_y
        ground_far = np.array([58, 68, 138], dtype=np.float32)
        ground_near = np.array([48, 56, 120], dtype=np.float32)
        t_g = np.linspace(0.0, 1.0, max(1, ground_h), dtype=np.float32)[:, None]
        ground_rows = (ground_far * (1.0 - t_g) + ground_near * t_g).astype(np.uint8)
        frame[horizon_y:, :, :] = ground_rows[:, None, :]

        # Gentle sinusoidal lateral sway and curve to mimic driving along a track oval
        phase = idx * 0.08
        lateral_offset = math.sin(phase) * (w * 0.08)
        curve_amount = math.cos(phase * 0.5) * (w * 0.14)

        # Draw adjacent lane dividers (dimmer) and the center target stripe (bright white)
        for lane_shift, color, base_thick in (
            (-0.48, (205, 205, 205), 10),
            (0.0, (245, 245, 245), 16),
            (0.48, (205, 205, 205), 10),
        ):
            pts: list[tuple[int, int]] = []
            steps = 28
            for s in range(steps):
                depth = s / (steps - 1)  # 0 at horizon, 1 at bottom of frame
                y = round(horizon_y + depth * (ground_h - 1))
                # Perspective multiplier narrows lanes near the horizon and widens them near the bumper.
                perspective = 0.25 + 0.75 * depth
                cx = (
                    w * 0.5
                    + lane_shift * w * 0.85 * perspective
                    + lateral_offset * perspective
                    # Quadratic curve term bends the far horizon more strongly than the foreground.
                    + curve_amount * ((1.0 - depth) ** 2)
                )
                pts.append((round(cx), y))
            for i in range(len(pts) - 1):
                depth = i / max(1, len(pts) - 2)
                thickness = max(2, round(base_thick * (0.2 + 0.8 * depth)))
                cv2.line(frame, pts[i], pts[i + 1], color, thickness, lineType=cv2.LINE_AA)

        return frame

    def close(self) -> None:
        self._is_open = False

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()
