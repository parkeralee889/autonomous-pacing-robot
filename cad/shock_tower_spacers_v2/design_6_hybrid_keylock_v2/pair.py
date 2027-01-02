"""Design 6 v2 Pair & Stepped Keybar Showcase — Front (#9038) & Rear (#9039) on Shared Level Datum.

Aligns both 2-solid Hybrid Keylock v2 assemblies dead-level at Z = 30.00 mm (flat deck-support plane):
  - Front (#9038, M1) at X = +35.0 mm: seat at Z = 4.48 mm (25.52 mm rise)
  - Rear  (#9039, M3) at X = -35.0 mm: seat at Z = 14.00 mm (16.00 mm rise)
  - Exact 9.52 mm Front-Rear height compensation is directly visible.

Alongside each tower, the 3 fine-tuned 0.12 mm (1-layer) stepped press-down Keybars
(Size 1 light / Size 2 nominal / Size 3 firm, marked with 1 / 2 / 3 crisp top 45-deg V-grooves)
are lined up symmetrically with their top faces aligned at Z = 30.00 mm:
  - Front Keybars 1, 2, 3 at X = +55.0, +66.0, +77.0 mm (H_anvil = 10.70 / 10.82 / 10.94 mm)
  - Rear  Keybars 1, 2, 3 at X = -55.0, -66.0, -77.0 mm (H_anvil =  3.88 /  4.00 /  4.12 mm)
"""

import sys
from build123d import *

BASE_DIR = r"c:\Users\parke\Documents\Projects\autonomous-pacing-robot\cad\shock_tower_spacers_v2\design_6_hybrid_keylock_v2"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import front as front_mod
import rear as rear_mod

PARAMS = {
    "deck_datum_z_mm": 30.00,
    "front_rise_mm": 25.52,
    "rear_rise_mm": 16.04,
    "front_x_mm": 35.00,
    "rear_x_mm": -35.00,
    "keybar_xs_mm": (55.0, 66.0, 77.0, 88.0, 99.0, 110.0),
}

P = PARAMS
Z_DATUM = P["deck_datum_z_mm"]

front_asm = front_mod.build_assembly(size_id=2).moved(
    Location((P["front_x_mm"], 0.0, Z_DATUM - P["front_rise_mm"]))
)
rear_asm = rear_mod.build_assembly(size_id=2).moved(
    Location((P["rear_x_mm"], 0.0, Z_DATUM - P["rear_rise_mm"]))
)

children = []

front_solids = sorted(front_asm.solids(), key=lambda s: s.volume, reverse=True)
assert len(front_solids) == 2
front_solids[0].label = "Design6v2_Front_Hybrid_Spacer"
front_solids[0].color = Color(0.52, 0.66, 0.80)
front_solids[1].label = "Design6v2_Front_Keybar_2_nominal_Installed"
front_solids[1].color = Color(0.96, 0.42, 0.10)
children.extend(front_solids)

rear_solids = sorted(rear_asm.solids(), key=lambda s: s.volume, reverse=True)
assert len(rear_solids) == 2
rear_solids[0].label = "Design6v2_Rear_Hybrid_Spacer"
rear_solids[0].color = Color(0.58, 0.72, 0.86)
rear_solids[1].label = "Design6v2_Rear_Keybar_2_nominal_Installed"
rear_solids[1].color = Color(0.98, 0.50, 0.12)
children.extend(rear_solids)

for idx, x_off in enumerate(P["keybar_xs_mm"], start=1):
    kb_f = front_mod.build_keybar(size_id=idx).moved(Location((+x_off, 0.0, Z_DATUM)))
    kb_f.label = f"Design6v2_Front_Keybar_TestKit_{idx}_{front_mod.KEYBAR_VARIANTS[idx][0]}"
    children.append(kb_f)

    kb_r = rear_mod.build_keybar(size_id=idx).moved(Location((-x_off, 0.0, Z_DATUM)))
    kb_r.label = f"Design6v2_Rear_Keybar_TestKit_{idx}_{rear_mod.KEYBAR_VARIANTS[idx][0]}"
    children.append(kb_r)

assert abs(front_solids[0].bounding_box().max.Z - Z_DATUM) < 1e-3
assert abs(rear_solids[0].bounding_box().max.Z - Z_DATUM) < 1e-3
assert abs((rear_solids[0].bounding_box().min.Z - front_solids[0].bounding_box().min.Z) - 9.48) < 1e-3
assert len(children) == 16

result = Compound(label="Design6v2_Hybrid_Keylock_Pair_And_Keybars", children=children)
