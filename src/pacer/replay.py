# [FOR PC TESTING] Windows PC replay and overlay inspection tool — never runs while driving the car.
#
# Design overview:
#   - Lets you inspect recorded laps on a PC with the exact same `preprocess.py` crop, resize,
#     and row-anchor geometry used on the Pi 5.
#   - `render_overlay()` already includes hooks for future lane-stripe points and Pure Pursuit
#     target crosshairs so the same viewer can later debug live ML predictions.
#   - Supports both interactive keyboard scrubbing and headless PNG/video export for automation.
"""PC video replay and diagnostic overlay tool for recorded track sessions."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

import cv2
import numpy as np

from pacer.camera import VideoFileSource
from pacer.config import DEFAULT_ROBOT_CONFIG_PATH, RobotConfig, load_robot_config
from pacer.preprocess import (
    compute_crop_box,
    map_preprocessed_to_raw,
    preprocess_frame,
    row_anchor_y_positions,
)


# [FUNCTION] Resolve either a session directory (checking session.json first) or a direct video path.
def resolve_video_path(target: str | Path) -> Path:
    """Resolve either a session directory (containing session.json / video.*) or a video file."""
    path = Path(target)
    if path.is_file():
        return path
    if not path.is_dir():
        raise FileNotFoundError(f"Session folder or video file not found: {path}")

    # Prefer the exact filename recorded in session.json when available.
    meta_path = path / "session.json"
    if meta_path.exists():
        with meta_path.open("r", encoding="utf-8") as handle:
            meta = json.load(handle)
        video_file = meta.get("video_file")
        if video_file:
            candidate = path / str(video_file)
            if candidate.exists():
                return candidate

    # Fallback: search for `video.<ext>` or the first video file in the folder.
    for ext in ("avi", "mp4", "mkv", "mov"):
        candidate = path / f"video.{ext}"
        if candidate.exists():
            return candidate
        matches = sorted(path.glob(f"*.{ext}"))
        if matches:
            return matches[0]

    raise FileNotFoundError(f"No video file found inside session directory: {path}")


# [FUNCTION] Non-destructively draw diagnostic overlays onto a copy of one raw BGR video frame.
def render_overlay(
    frame_bgr: np.ndarray,
    robot_cfg: RobotConfig,
    *,
    frame_index: int = 0,
    dt_ms: float | None = None,
    stripe_points_preprocessed: Sequence[tuple[float, float]] | None = None,
    target_point_preprocessed: tuple[float, float] | None = None,
    show_row_anchors: bool = True,
    show_model_pip: bool = False,
) -> np.ndarray:
    """Draw crop boundary, row-anchor grid, optional detections, PIP, and HUD onto a frame copy."""
    canvas = frame_bgr.copy()
    raw_h, raw_w = canvas.shape[:2]
    prep_cfg = robot_cfg.preprocess
    crop = compute_crop_box(raw_w, raw_h, prep_cfg)

    # Dim the top cropped-out sky/bleacher region
    if crop.y1 > 0:
        canvas[: crop.y1, :] = (canvas[: crop.y1, :].astype(np.float32) * 0.4).astype(np.uint8)
    if crop.y2 < raw_h:
        canvas[crop.y2 :, :] = (canvas[crop.y2 :, :].astype(np.float32) * 0.4).astype(np.uint8)

    # Subtle vertical center-of-car reference line (v1 drives centered over the stripe)
    center_x = raw_w // 2
    cv2.line(canvas, (center_x, crop.y1), (center_x, crop.y2 - 1), (180, 180, 180), 1, cv2.LINE_AA)

    # Optional horizontal row-anchor grid lines mapped back to raw coordinates
    if show_row_anchors:
        anchors_y = row_anchor_y_positions(
            prep_cfg.output_height,
            robot_cfg.perception.num_row_anchors,
        )
        grid_overlay = canvas.copy()
        for ay in anchors_y:
            _, ry = map_preprocessed_to_raw(0.0, float(ay), raw_w, raw_h, prep_cfg)
            iy = round(ry)
            if 0 <= iy < raw_h:
                cv2.line(grid_overlay, (0, iy), (raw_w - 1, iy), (220, 220, 120), 1)
        # Blend at 35% opacity so the painted track lines underneath remain easy to see.
        cv2.addWeighted(grid_overlay, 0.35, canvas, 0.65, 0.0, dst=canvas)

    # Crisp crop boundary lines
    cv2.line(canvas, (0, crop.y1), (raw_w - 1, crop.y1), (0, 220, 255), 2, cv2.LINE_AA)
    cv2.putText(
        canvas,
        f"Crop {round(prep_cfg.crop_top_fraction * 100)}%",
        (12, max(20, crop.y1 - 8)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 220, 255),
        2,
        cv2.LINE_AA,
    )
    if crop.y2 < raw_h:
        cv2.line(canvas, (0, crop.y2), (raw_w - 1, crop.y2), (0, 220, 255), 2, cv2.LINE_AA)

    # Optional detected stripe points and connecting polyline (from 320x180 coords)
    if stripe_points_preprocessed:
        raw_pts = [
            map_preprocessed_to_raw(px, py, raw_w, raw_h, prep_cfg)
            for (px, py) in stripe_points_preprocessed
        ]
        int_pts = np.array([(round(rx), round(ry)) for (rx, ry) in raw_pts], dtype=np.int32)
        if len(int_pts) >= 2:
            cv2.polylines(canvas, [int_pts], isClosed=False, color=(40, 230, 80), thickness=3, lineType=cv2.LINE_AA)
        for pt in int_pts:
            cv2.circle(canvas, tuple(int(v) for v in pt), 5, (40, 230, 80), -1, lineType=cv2.LINE_AA)
            cv2.circle(canvas, tuple(int(v) for v in pt), 5, (0, 60, 0), 1, lineType=cv2.LINE_AA)

    # Optional Pure Pursuit target crosshair (from 320x180 coords)
    if target_point_preprocessed is not None:
        tx, ty = map_preprocessed_to_raw(
            target_point_preprocessed[0],
            target_point_preprocessed[1],
            raw_w,
            raw_h,
            prep_cfg,
        )
        itx, ity = round(tx), round(ty)
        radius = 12
        cv2.circle(canvas, (itx, ity), radius, (0, 255, 255), 2, lineType=cv2.LINE_AA)
        cv2.line(canvas, (itx - radius - 5, ity), (itx + radius + 5, ity), (0, 255, 255), 2)
        cv2.line(canvas, (itx, ity - radius - 5), (itx, ity + radius + 5), (0, 255, 255), 2)

    # Optional picture-in-picture thumbnail showing exact model input (converted back to BGR for display)
    if show_model_pip:
        model_img = preprocess_frame(frame_bgr, prep_cfg)
        pip_bgr = (
            cv2.cvtColor(model_img, cv2.COLOR_RGB2BGR)
            if prep_cfg.color_format == "RGB"
            else model_img
        )
        margin = 12
        max_pip_w = max(80, raw_w // 3)
        pip_w = min(pip_bgr.shape[1], max_pip_w)
        pip_h = max(1, round(pip_bgr.shape[0] * (pip_w / pip_bgr.shape[1])))
        if pip_w != pip_bgr.shape[1] or pip_h != pip_bgr.shape[0]:
            pip_bgr = cv2.resize(pip_bgr, (pip_w, pip_h), interpolation=cv2.INTER_AREA)

        x0 = raw_w - pip_w - margin
        y0 = margin
        if x0 >= 0 and y0 + pip_h <= raw_h:
            cv2.rectangle(canvas, (x0 - 2, y0 - 2), (x0 + pip_w + 2, y0 + pip_h + 2), (0, 220, 255), 2)
            canvas[y0 : y0 + pip_h, x0 : x0 + pip_w] = pip_bgr
            cv2.putText(
                canvas,
                f"Model {prep_cfg.output_width}x{prep_cfg.output_height} {prep_cfg.color_format}",
                (x0, min(raw_h - 6, y0 + pip_h + 18)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.48,
                (0, 220, 255),
                1,
                cv2.LINE_AA,
            )

    # Top-left HUD bar
    fps_text = f"{1000.0 / dt_ms:.1f} FPS ({dt_ms:.1f} ms)" if (dt_ms and dt_ms > 0) else "-- FPS"
    hud = (
        f"Frame {frame_index}  |  {fps_text}  |  "
        f"{raw_w}x{raw_h} -> {prep_cfg.output_width}x{prep_cfg.output_height} {prep_cfg.color_format}"
    )
    (tw, th), _ = cv2.getTextSize(hud, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
    cv2.rectangle(canvas, (8, 8), (22 + tw, 18 + th + 6), (20, 20, 20), -1)
    cv2.putText(
        canvas,
        hud,
        (14, 14 + th),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (245, 245, 245),
        1,
        cv2.LINE_AA,
    )

    return canvas


# [FUNCTION] Render a single frame with overlays and save as an image without opening a GUI window.
def export_snapshot(
    video_path: str | Path,
    robot_cfg: RobotConfig,
    output_path: str | Path,
    *,
    frame_index: int = 0,
    show_row_anchors: bool = True,
    show_model_pip: bool = False,
) -> Path:
    """Render a single annotated frame to an image file without opening a GUI window."""
    resolved = resolve_video_path(video_path)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    with VideoFileSource(resolved) as source:
        if frame_index > 0:
            source.seek(frame_index)
        packet = source.read()
        if packet is None:
            raise ValueError(f"Could not read frame {frame_index} from {resolved}.")
        dt_ms = source.get_dt_ms(packet.frame_index)
        if dt_ms is None and source.actual_fps > 0:
            dt_ms = 1000.0 / source.actual_fps
        annotated = render_overlay(
            packet.frame_bgr,
            robot_cfg,
            frame_index=packet.frame_index,
            dt_ms=dt_ms,
            show_row_anchors=show_row_anchors,
            show_model_pip=show_model_pip,
        )

    if not cv2.imwrite(str(out), annotated):
        raise RuntimeError(f"Failed to write snapshot image to {out}.")
    return out


# [FUNCTION] Render every frame of a session video with overlays to a new video file headlessly.
def export_replay_video(
    video_path: str | Path,
    robot_cfg: RobotConfig,
    output_path: str | Path,
    *,
    show_row_anchors: bool = True,
    show_model_pip: bool = False,
) -> Path:
    """Render every frame of a session video with overlays to a new video file (headless)."""
    resolved = resolve_video_path(video_path)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    with VideoFileSource(resolved) as source:
        width, height = source.actual_resolution
        fps = source.actual_fps if source.actual_fps > 0 else 30.0
        fourcc = cv2.VideoWriter_fourcc(*robot_cfg.recorder.video_codec)
        writer = cv2.VideoWriter(str(out), fourcc, fps, (width, height))
        if not writer.isOpened():
            raise RuntimeError(f"Failed to open VideoWriter for {out}.")
        try:
            while True:
                packet = source.read()
                if packet is None:
                    break
                dt_ms = source.get_dt_ms(packet.frame_index)
                if dt_ms is None and fps > 0:
                    dt_ms = 1000.0 / fps
                annotated = render_overlay(
                    packet.frame_bgr,
                    robot_cfg,
                    frame_index=packet.frame_index,
                    dt_ms=dt_ms,
                    show_row_anchors=show_row_anchors,
                    show_model_pip=show_model_pip,
                )
                writer.write(annotated)
        finally:
            writer.release()
    return out


# [FUNCTION] Open an OpenCV window with play/pause, frame stepping, overlay toggles, and snapshots.
def run_interactive_replay(
    video_path: str | Path,
    robot_cfg: RobotConfig,
    *,
    show_row_anchors: bool = True,
    show_model_pip: bool = False,
) -> None:
    """Open an interactive OpenCV replay window with keyboard scrubbing and snapshots."""
    resolved = resolve_video_path(video_path)
    window_name = f"pacer-replay: {resolved.parent.name}/{resolved.name}"
    paused = False
    grid_on = show_row_anchors
    pip_on = show_model_pip
    snapshot_dir = resolved.parent / "snapshots"

    with VideoFileSource(resolved) as source:
        delay_ms = max(1, round(1000.0 / (source.actual_fps or 30.0)))
        current_index = 0
        current_packet = source.read()
        if current_packet is None:
            raise ValueError(f"Video file contains no readable frames: {resolved}")

        try:
            while True:
                dt_ms = source.get_dt_ms(current_packet.frame_index)
                if dt_ms is None and source.actual_fps > 0:
                    dt_ms = 1000.0 / source.actual_fps
                annotated = render_overlay(
                    current_packet.frame_bgr,
                    robot_cfg,
                    frame_index=current_packet.frame_index,
                    dt_ms=dt_ms,
                    show_row_anchors=grid_on,
                    show_model_pip=pip_on,
                )
                cv2.imshow(window_name, annotated)

                # `waitKeyEx(0)` blocks indefinitely while paused; `delay_ms` paces normal playback.
                wait = 0 if paused else delay_ms
                key = cv2.waitKeyEx(wait)
                if key in (ord("q"), 27):
                    break
                elif key == ord(" "):
                    paused = not paused
                elif key == ord("g"):
                    grid_on = not grid_on
                elif key == ord("c"):
                    pip_on = not pip_on
                elif key == ord("s"):
                    # Save both raw full-res and exact preprocessed model-input PNGs for debugging/labeling.
                    snapshot_dir.mkdir(parents=True, exist_ok=True)
                    raw_out = snapshot_dir / f"frame_{current_packet.frame_index:06d}_raw.png"
                    prep_out = snapshot_dir / f"frame_{current_packet.frame_index:06d}_model.png"
                    cv2.imwrite(str(raw_out), current_packet.frame_bgr)
                    model_img = preprocess_frame(current_packet.frame_bgr, robot_cfg.preprocess)
                    model_bgr = (
                        cv2.cvtColor(model_img, cv2.COLOR_RGB2BGR)
                        if robot_cfg.preprocess.color_format == "RGB"
                        else model_img
                    )
                    cv2.imwrite(str(prep_out), model_bgr)
                    print(f"Saved snapshot: {raw_out} and {prep_out}")
                # Support both letter keys and platform-specific arrow key codes (Windows: 2555904/2424832, Linux: 83/81).
                elif key in (ord("n"), 2555904, 83):  # 'n' or Right arrow
                    paused = True
                    next_pkt = source.read()
                    if next_pkt is not None:
                        current_packet = next_pkt
                        current_index = current_packet.frame_index
                elif key in (ord("p"), 2424832, 81):  # 'p' or Left arrow
                    paused = True
                    target = max(0, current_index - 1)
                    source.seek(target)
                    prev_pkt = source.read()
                    if prev_pkt is not None:
                        current_packet = prev_pkt
                        current_index = current_packet.frame_index
                elif not paused:
                    next_pkt = source.read()
                    if next_pkt is None:
                        paused = True
                    else:
                        current_packet = next_pkt
                        current_index = current_packet.frame_index
        finally:
            cv2.destroyAllWindows()


# [FUNCTION] Build the command-line argument parser for `pacer-replay`.
def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pacer-replay",
        description="Replay a recorded track session with crop, row-anchor, and model PIP overlays.",
    )
    parser.add_argument(
        "target",
        type=Path,
        help="Path to a recorded session folder or a video file.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_ROBOT_CONFIG_PATH,
        help="Path to robot YAML config (default: config/robot.yaml).",
    )
    parser.add_argument(
        "--no-grid",
        action="store_true",
        help="Hide horizontal row-anchor grid lines.",
    )
    parser.add_argument(
        "--pip",
        action="store_true",
        help="Show the exact 320x180 model input as a top-right picture-in-picture.",
    )
    parser.add_argument(
        "--export-video",
        type=Path,
        default=None,
        help="Render the annotated replay to a video file instead of opening a window.",
    )
    parser.add_argument(
        "--export-snapshot",
        type=Path,
        default=None,
        help="Save a single annotated frame as a PNG image instead of opening a window.",
    )
    parser.add_argument(
        "--snapshot-frame",
        type=int,
        default=0,
        help="Frame index used with --export-snapshot (default: 0).",
    )
    return parser


# [FUNCTION] CLI entry point dispatching to snapshot export, video export, or interactive replay.
def main(argv: Sequence[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    robot_cfg = load_robot_config(args.config)
    show_grid = not args.no_grid

    if args.export_snapshot is not None:
        out = export_snapshot(
            args.target,
            robot_cfg,
            args.export_snapshot,
            frame_index=args.snapshot_frame,
            show_row_anchors=show_grid,
            show_model_pip=args.pip,
        )
        print(f"Saved snapshot to: {out}")
        return 0

    if args.export_video is not None:
        out = export_replay_video(
            args.target,
            robot_cfg,
            args.export_video,
            show_row_anchors=show_grid,
            show_model_pip=args.pip,
        )
        print(f"Saved replay video to: {out}")
        return 0

    run_interactive_replay(
        args.target,
        robot_cfg,
        show_row_anchors=show_grid,
        show_model_pip=args.pip,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
