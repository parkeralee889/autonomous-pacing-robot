# [FOR PC TESTING] Automated pytest checks — only runs on your PC, never on the car.
#
# Test scope:
#   Verifies `LatestFrameCamera`'s background reader thread using a deterministic fake
#   source (`_BurstFrameSource`) so tests stay 100% hardware-free and fast on Windows.
"""Tests for LatestFrameCamera background draining and stale-frame dropping."""

from __future__ import annotations

import subprocess
import threading
import time
from typing import Self

import numpy as np
import pytest

from pacer.camera import FramePacket, LatestFrameCamera, apply_v4l2_power_line_frequency


# [HELPER CLASS] Minimal FrameSource emitting tiny blank frames at a controllable cadence.
class _BurstFrameSource:
    """Deterministic fake camera that emits frames quickly until stopped or exhausted."""

    def __init__(
        self,
        *,
        max_frames: int | None = None,
        frame_interval_s: float = 0.0,
        fps: float = 90.0,
    ) -> None:
        self._max_frames = max_frames
        self._frame_interval_s = frame_interval_s
        self._fps = fps
        self._index = 0
        self._closed = threading.Event()
        self._blank = np.zeros((16, 16, 3), dtype=np.uint8)

    @property
    def actual_resolution(self) -> tuple[int, int]:
        return (16, 16)

    @property
    def actual_fps(self) -> float:
        return self._fps

    def open(self) -> None:
        self._closed.clear()
        self._index = 0

    def read(self) -> FramePacket | None:
        if self._closed.is_set():
            return None
        if self._max_frames is not None and self._index >= self._max_frames:
            return None
        if self._frame_interval_s > 0:
            self._closed.wait(self._frame_interval_s)
            if self._closed.is_set():
                return None
        idx = self._index
        self._index += 1
        return FramePacket(
            frame_bgr=self._blank,
            frame_index=idx,
            timestamp_s=idx / self._fps,
            wall_time_iso="2026-12-29T00:00:00.000+00:00",
        )

    def close(self) -> None:
        self._closed.set()

    def __enter__(self) -> Self:
        self.open()
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()


# [TEST] Slow consumer skips stale intermediate frames and thread shuts down cleanly on exit.
def test_latest_frame_camera_drops_stale_frames() -> None:
    # Fast ~500 Hz source feeding a slow consumer (~20 ms per frame)
    inner = _BurstFrameSource(frame_interval_s=0.002, fps=90.0)
    cam = LatestFrameCamera(inner, read_timeout_s=0.5)

    received: list[int] = []
    with cam:
        assert cam.actual_fps == 90.0
        assert cam.actual_resolution == (16, 16)
        first = cam.read()
        assert first is not None
        received.append(first.frame_index)

        for _ in range(4):
            time.sleep(0.02)
            pkt = cam.read()
            assert pkt is not None
            received.append(pkt.frame_index)

        captured = cam.total_captured_frames
        dropped = cam.dropped_frames

    # Consumer should have skipped intermediate stale frames
    assert received == sorted(received)
    assert received[-1] > received[0] + (len(received) - 1)
    assert dropped > 0
    assert captured >= len(received) + dropped
    assert cam._thread is None


# [TEST] Finite source triggers clean EOF (`None`) once the final frame is drained.
def test_latest_frame_camera_handles_eof() -> None:
    inner = _BurstFrameSource(max_frames=3, frame_interval_s=0.005, fps=90.0)
    seen: list[int] = []
    with LatestFrameCamera(inner, read_timeout_s=0.5) as cam:
        while True:
            pkt = cam.read()
            if pkt is None:
                break
            seen.append(pkt.frame_index)

    assert len(seen) >= 1
    assert seen[-1] == 2
    assert cam.total_captured_frames == 3


# [TEST] Verify V4L2 power_line_frequency command construction on Linux and no-op on non-Linux.
def test_apply_v4l2_power_line_frequency(monkeypatch: pytest.MonkeyPatch) -> None:
    recorded_cmds: list[list[str]] = []

    def _fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        recorded_cmds.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr("pacer.camera.subprocess.run", _fake_run)
    monkeypatch.setattr("pacer.camera.sys.platform", "linux")

    assert apply_v4l2_power_line_frequency(0, "disabled") is True
    assert apply_v4l2_power_line_frequency("/dev/video2", "60hz") is True
    assert recorded_cmds == [
        ["v4l2-ctl", "-d", "/dev/video0", "-c", "power_line_frequency=0"],
        ["v4l2-ctl", "-d", "/dev/video2", "-c", "power_line_frequency=2"],
    ]

    # Non-Linux platforms skip v4l2-ctl cleanly
    recorded_cmds.clear()
    monkeypatch.setattr("pacer.camera.sys.platform", "win32")
    assert apply_v4l2_power_line_frequency(0, "disabled") is False
    assert recorded_cmds == []
