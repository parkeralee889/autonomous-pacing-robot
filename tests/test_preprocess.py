# [FOR PC TESTING] Automated pytest checks — only runs on your PC, never on the car.
#
# Test scope:
#   Verifies the shared preprocessing contract (crop rectangle, resize/color conversion,
#   NCHW float32 tensor normalization, row-anchor spacing, and reverse coordinate mapping)
#   using synthetic in-memory NumPy images.
"""Tests for shared image preprocessing and coordinate mapping."""

from __future__ import annotations

import numpy as np
import pytest

from pacer.config import PreprocessConfig
from pacer.preprocess import (
    compute_crop_box,
    map_preprocessed_to_raw,
    preprocess_frame,
    row_anchor_y_positions,
    to_model_tensor,
)


# [HELPER] Build a standard 35%-top-crop 320x180 PreprocessConfig for tests.
def _default_preprocess_cfg(color_format: str = "RGB") -> PreprocessConfig:
    return PreprocessConfig(
        crop_top_fraction=0.35,
        crop_bottom_fraction=0.0,
        output_width=320,
        output_height=180,
        color_format=color_format,
    )


# [TEST] Confirm crop_top_fraction=0.35 trims the top 252 rows of a 1280x720 frame.
def test_compute_crop_box_1280x720() -> None:
    cfg = _default_preprocess_cfg()
    box = compute_crop_box(1280, 720, cfg)
    assert box.x1 == 0
    assert box.x2 == 1280
    assert box.y1 == round(720 * 0.35)  # 252
    assert box.y2 == 720
    assert box.width == 1280
    assert box.height == 468


# [TEST] Verify output shape (180, 320, 3), uint8 contiguity, sky removal, and BGR->RGB swap.
def test_preprocess_frame_shape_dtype_and_bgr_to_rgb() -> None:
    cfg = _default_preprocess_cfg("RGB")
    # Pure BGR red (0, 0, 255) in the ground region; pure BGR blue (255, 0, 0) in sky
    raw = np.zeros((720, 1280, 3), dtype=np.uint8)
    raw[:252, :, :] = (255, 0, 0)
    raw[252:, :, :] = (0, 0, 255)

    out = preprocess_frame(raw, cfg)
    assert out.shape == (180, 320, 3)
    assert out.dtype == np.uint8
    assert out.flags["C_CONTIGUOUS"]
    # After BGR -> RGB conversion, pure red should be (255, 0, 0)
    assert tuple(int(c) for c in out[0, 0]) == (255, 0, 0)
    assert tuple(int(c) for c in out[-1, -1]) == (255, 0, 0)


# [TEST] Confirm color_format='BGR' leaves channel order untouched.
def test_preprocess_frame_bgr_keeps_channel_order() -> None:
    cfg = _default_preprocess_cfg("BGR")
    raw = np.full((720, 1280, 3), (10, 20, 200), dtype=np.uint8)
    out = preprocess_frame(raw, cfg)
    assert tuple(int(c) for c in out[90, 160]) == (10, 20, 200)


# [TEST] Verify HWC uint8 [0..255] converts to NCHW (1, 3, H, W) float32 [0.0..1.0].
def test_to_model_tensor() -> None:
    img = np.full((180, 320, 3), 255, dtype=np.uint8)
    tensor = to_model_tensor(img)
    assert tensor.shape == (1, 3, 180, 320)
    assert tensor.dtype == np.float32
    assert np.allclose(tensor, 1.0)

    zeros = np.zeros((180, 320, 3), dtype=np.uint8)
    assert np.allclose(to_model_tensor(zeros), 0.0)


# [TEST] Confirm 18 row anchors are strictly increasing and stay inside image height bounds.
def test_row_anchor_y_positions() -> None:
    anchors = row_anchor_y_positions(180, 18)
    assert anchors.shape == (18,)
    assert np.all(np.diff(anchors) > 0)
    assert anchors[0] >= 0.0
    assert anchors[-1] <= 179.0


# [TEST] Check corners and center map accurately from 320x180 back to raw 1280x720 coords.
def test_map_preprocessed_to_raw_geometry() -> None:
    cfg = _default_preprocess_cfg()
    box = compute_crop_box(1280, 720, cfg)

    assert map_preprocessed_to_raw(0.0, 0.0, 1280, 720, cfg) == pytest.approx((0.0, float(box.y1)))
    assert map_preprocessed_to_raw(320.0, 180.0, 1280, 720, cfg) == pytest.approx((1280.0, 720.0))
    assert map_preprocessed_to_raw(160.0, 90.0, 1280, 720, cfg) == pytest.approx(
        (640.0, box.y1 + box.height / 2.0)
    )
