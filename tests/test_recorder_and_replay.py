# [FOR PC TESTING] Automated pytest checks — only runs on your PC, never on the car.
#
# Test scope:
#   Single headless end-to-end smoke test covering the full data pipeline:
#   SyntheticTrackCamera -> SessionRecorder -> VideoFileSource/seek -> render_overlay ->
#   headless PNG snapshot export -> headless annotated video export.
"""End-to-end headless tests for synthetic camera, recorder, and replay overlays."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import cv2
import numpy as np

from pacer.camera import SyntheticTrackCamera, VideoFileSource
from pacer.config import (
    DEFAULT_CALIBRATION_CONFIG_PATH,
    DEFAULT_ROBOT_CONFIG_PATH,
    load_config,
)
from pacer.recorder import SessionRecorder
from pacer.replay import (
    export_replay_video,
    export_snapshot,
    render_overlay,
    resolve_video_path,
)


# [TEST] Record 12 synthetic frames, validate output artifacts, seeking, overlays, and exports.
def test_record_and_replay_end_to_end(tmp_path: Path) -> None:
    app_cfg = load_config(DEFAULT_ROBOT_CONFIG_PATH, DEFAULT_CALIBRATION_CONFIG_PATH)
    cam = SyntheticTrackCamera(width=640, height=360, fps=30.0)
    recorder = SessionRecorder(
        cam,
        app_cfg,
        output_dir=tmp_path / "sessions",
        label="unit test!",
    )

    session_dir = recorder.run(max_frames=12, preview=False)
    assert session_dir.exists()
    assert session_dir.name.endswith("_unit_test")

    video_path = session_dir / f"video.{app_cfg.robot.recorder.video_format}"
    csv_path = session_dir / "frames.csv"
    meta_path = session_dir / "session.json"

    assert video_path.exists() and video_path.stat().st_size > 0
    assert csv_path.exists() and csv_path.stat().st_size > 0
    assert meta_path.exists() and meta_path.stat().st_size > 0

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    assert meta["frame_count"] == 12
    assert meta["raw_resolution"] == [640, 360]
    assert meta["video_file"] == video_path.name
    assert "robot_config" in meta and "calibration_config" in meta

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 12
    assert int(rows[0]["frame_index"]) == 0
    assert int(rows[-1]["frame_index"]) == 11

    resolved = resolve_video_path(session_dir)
    assert resolved == video_path

    # Verify VideoFileSource reads and seeks properly
    with VideoFileSource(resolved) as src:
        assert src.actual_resolution == (640, 360)
        assert src.frame_count == 12
        pkt0 = src.read()
        assert pkt0 is not None
        original_copy = pkt0.frame_bgr.copy()

        # Verify render_overlay does not mutate original frame and handles detections + PIP
        annotated = render_overlay(
            pkt0.frame_bgr,
            app_cfg.robot,
            frame_index=pkt0.frame_index,
            dt_ms=33.3,
            stripe_points_preprocessed=[(160.0, 40.0), (158.0, 100.0), (155.0, 160.0)],
            target_point_preprocessed=(159.0, 80.0),
            show_row_anchors=True,
            show_model_pip=True,
        )
        assert np.array_equal(pkt0.frame_bgr, original_copy)
        assert annotated.shape == pkt0.frame_bgr.shape
        assert not np.array_equal(annotated, pkt0.frame_bgr)

        src.seek(5)
        pkt5 = src.read()
        assert pkt5 is not None and pkt5.frame_index == 5

    # Verify headless snapshot export
    snap_path = tmp_path / "exports" / "snap.png"
    out_snap = export_snapshot(
        session_dir,
        app_cfg.robot,
        snap_path,
        frame_index=3,
        show_row_anchors=True,
        show_model_pip=True,
    )
    assert out_snap == snap_path and snap_path.exists()
    loaded_snap = cv2.imread(str(snap_path))
    assert loaded_snap is not None and loaded_snap.shape == (360, 640, 3)

    # Verify headless video export
    out_video_path = tmp_path / "exports" / "replay.avi"
    out_vid = export_replay_video(
        session_dir,
        app_cfg.robot,
        out_video_path,
        show_row_anchors=True,
        show_model_pip=True,
    )
    assert out_vid == out_video_path and out_video_path.exists() and out_video_path.stat().st_size > 0
    with VideoFileSource(out_video_path) as replay_src:
        assert replay_src.frame_count == 12
