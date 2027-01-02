"""Export all 8 individual pre-oriented Bambu Studio print-ready STL & STEP files for Design 6 v2.

Every exported part is:
  - Flipped 180 deg around X (Rot(180, 0, 0)) so its flat top deck-support / keybar bed face sits
    strictly on Z_min = 0.000 mm in native upright Bambu Studio orientation (print_up = [0, 0, +1]).
  - Centered symmetrically at XY = (0.000, 0.000) mm.
  - Exported in BOTH fine-mesh .stl (tolerance=0.005 mm) AND ISO-10303 .step.

Outputs in design_6_hybrid_keylock_v2/print_ready/:
  1. front_spacer.{stl,step}
  2. front_keybar_1_light.{stl,step}
  3. front_keybar_2_nominal.{stl,step}
  4. front_keybar_3_firm.{stl,step}
  5. rear_spacer.{stl,step}
  6. rear_keybar_1_light.{stl,step}
  7. rear_keybar_2_nominal.{stl,step}
  8. rear_keybar_3_firm.{stl,step}
  + print_ready_plate.step (build-plate layout preview)
"""

import os
import sys
from build123d import *

BASE_DIR = r"c:\Users\parke\Documents\Projects\autonomous-pacing-robot\cad\shock_tower_spacers_v2\design_6_hybrid_keylock_v2"
OUT_DIR = os.path.join(BASE_DIR, "print_ready")
os.makedirs(OUT_DIR, exist_ok=True)

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import front as front_mod
import rear as rear_mod


def orient_for_bambu_bed(part: Part) -> Part:
    """Flip top-face-down (Rot 180 around X), ground Z_min = 0.0, center XY = (0.0, 0.0)."""
    flipped = part.moved(Location(Rot(180.0, 0.0, 0.0)))
    bb = flipped.bounding_box()
    cx = 0.5 * (bb.min.X + bb.max.X)
    cy = 0.5 * (bb.min.Y + bb.max.Y)
    centered = flipped.moved(Location((-cx, -cy, -bb.min.Z)))
    centered.label = part.label
    centered.color = part.color
    bb2 = centered.bounding_box()
    assert abs(bb2.min.Z) < 1e-4, f"{part.label}: Z_min={bb2.min.Z}"
    assert abs(0.5 * (bb2.min.X + bb2.max.X)) < 1e-3, f"{part.label}: X not centered"
    assert abs(0.5 * (bb2.min.Y + bb2.max.Y)) < 1e-3, f"{part.label}: Y not centered"
    return centered


PARTS_TO_EXPORT = [
    ("front_spacer", front_mod.build_spacer()),
    ("front_keybar_1_light", front_mod.build_keybar(size_id=1)),
    ("front_keybar_2_nominal", front_mod.build_keybar(size_id=2)),
    ("front_keybar_3_firm", front_mod.build_keybar(size_id=3)),
    ("front_keybar_4_plus060", front_mod.build_keybar(size_id=4)),
    ("front_keybar_5_plus108", front_mod.build_keybar(size_id=5)),
    ("front_keybar_6_plus156", front_mod.build_keybar(size_id=6)),
    ("rear_spacer", rear_mod.build_spacer()),
    ("rear_keybar_1_light", rear_mod.build_keybar(size_id=1)),
    ("rear_keybar_2_nominal", rear_mod.build_keybar(size_id=2)),
    ("rear_keybar_3_firm", rear_mod.build_keybar(size_id=3)),
    ("rear_keybar_4_plus060", rear_mod.build_keybar(size_id=4)),
    ("rear_keybar_5_plus108", rear_mod.build_keybar(size_id=5)),
    ("rear_keybar_6_plus156", rear_mod.build_keybar(size_id=6)),
]

x_slots = [
    ("front_spacer", -32.0),
    ("rear_spacer", +2.0),
    ("front_keybar_1_light", -56.0),
    ("front_keybar_2_nominal", -68.0),
    ("front_keybar_3_firm", -80.0),
    ("front_keybar_4_plus060", -92.0),
    ("front_keybar_5_plus108", -104.0),
    ("front_keybar_6_plus156", -116.0),
    ("rear_keybar_1_light", +26.0),
    ("rear_keybar_2_nominal", +38.0),
    ("rear_keybar_3_firm", +50.0),
    ("rear_keybar_4_plus060", +62.0),
    ("rear_keybar_5_plus108", +74.0),
    ("rear_keybar_6_plus156", +86.0),
]
x_map = dict(x_slots)

plate_children = []
for stem, raw_part in PARTS_TO_EXPORT:
    bed_part = orient_for_bambu_bed(raw_part)
    stl_path = os.path.join(OUT_DIR, f"{stem}.stl")
    step_path = os.path.join(OUT_DIR, f"{stem}.step")
    export_stl(bed_part, stl_path, tolerance=0.005)
    export_step(bed_part, step_path)
    assert os.path.isfile(stl_path) and os.path.getsize(stl_path) > 1000, f"STL missing/empty: {stl_path}"
    assert os.path.isfile(step_path) and os.path.getsize(step_path) > 1000, f"STEP missing/empty: {step_path}"
    placed = bed_part.moved(Location((x_map[stem], 0.0, 0.0)))
    placed.label = stem
    placed.color = bed_part.color
    plate_children.append(placed)

result = Compound(label="Design6v2_BambuP2S_PrintReady_Kit", children=plate_children)
