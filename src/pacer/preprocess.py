# [FOR PI + PC TESTING] Shared crop/resize contract used identically on Pi 5 live driving,
# Windows PC replay viewer, and future RTX 3070 ML training.
"""Shared image preprocessing contract for Pi 5 runtime, PC replay, and ML training."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from pacer.config import PreprocessConfig


@dataclass(frozen=True)
class CropBox:
    """Pixel crop rectangle [x1:x2, y1:y2] in raw camera coordinates."""

    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def width(self) -> int:
        return self.x2 - self.x1

    @property
    def height(self) -> int:
        return self.y2 - self.y1


def compute_crop_box(frame_width: int, frame_height: int, cfg: PreprocessConfig) -> CropBox:
    """Compute the active ground-view crop rectangle for a raw camera frame."""
    if frame_width <= 0 or frame_height <= 0:
        raise ValueError(
            f"Frame dimensions must be positive, got width={frame_width}, height={frame_height}."
        )
    y1 = round(frame_height * cfg.crop_top_fraction)
    y2 = frame_height - round(frame_height * cfg.crop_bottom_fraction)
    if y2 <= y1:
        raise ValueError(
            f"Invalid crop rectangle for height={frame_height}: y1={y1}, y2={y2}."
        )
    return CropBox(x1=0, y1=y1, x2=frame_width, y2=y2)


def preprocess_frame(frame_bgr: np.ndarray, cfg: PreprocessConfig) -> np.ndarray:
    """Crop, resize, and convert a raw BGR frame into the exact model input image."""
    if frame_bgr.ndim != 3 or frame_bgr.shape[2] != 3:
        raise ValueError(
            f"Expected a 3-channel image with shape (H, W, 3), got {frame_bgr.shape}."
        )
    if frame_bgr.dtype != np.uint8:
        raise ValueError(f"Expected uint8 image data, got {frame_bgr.dtype}.")

    raw_height, raw_width = frame_bgr.shape[:2]
    crop = compute_crop_box(raw_width, raw_height, cfg)
    cropped = frame_bgr[crop.y1 : crop.y2, crop.x1 : crop.x2]

    interpolation = (
        cv2.INTER_AREA
        if (crop.width > cfg.output_width or crop.height > cfg.output_height)
        else cv2.INTER_LINEAR
    )
    resized = cv2.resize(
        cropped,
        (cfg.output_width, cfg.output_height),
        interpolation=interpolation,
    )

    if cfg.color_format == "RGB":
        resized = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)

    return np.ascontiguousarray(resized)


def to_model_tensor(image: np.ndarray) -> np.ndarray:
    """Convert an (H, W, 3) uint8 image to a normalized (1, 3, H, W) float32 NCHW tensor."""
    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError(f"Expected (H, W, 3) image, got {image.shape}.")
    if image.dtype != np.uint8:
        raise ValueError(f"Expected uint8 image, got {image.dtype}.")
    chw = np.transpose(image, (2, 0, 1)).astype(np.float32) / 255.0
    return np.ascontiguousarray(chw[np.newaxis, ...])


def row_anchor_y_positions(height: int, num_anchors: int) -> np.ndarray:
    """Return evenly spaced Y row-anchor coordinates within a preprocessed image."""
    if height < 2:
        raise ValueError(f"Image height must be >= 2, got {height}.")
    if num_anchors < 2:
        raise ValueError(f"num_anchors must be >= 2, got {num_anchors}.")
    return np.linspace(0.08 * (height - 1), 0.96 * (height - 1), num_anchors, dtype=np.float32)


def map_preprocessed_to_raw(
    x: float,
    y: float,
    raw_width: int,
    raw_height: int,
    cfg: PreprocessConfig,
) -> tuple[float, float]:
    """Map an (x, y) pixel coordinate from model input space back to raw camera space."""
    crop = compute_crop_box(raw_width, raw_height, cfg)
    raw_x = crop.x1 + (float(x) / cfg.output_width) * crop.width
    raw_y = crop.y1 + (float(y) / cfg.output_height) * crop.height
    return (raw_x, raw_y)
