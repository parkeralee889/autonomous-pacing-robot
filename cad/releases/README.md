# Printable CAD Releases (v1)

Frozen, print-ready `.step` parts and Bambu Studio `.3mf` project plates for the Traxxas Ford Fiesta ST Rally BL-2s (`#74154-4`) v1 build.

Only update this folder when cutting a verified hardware revision—active parametric edits belong in the Build123d `.py` source scripts (`cad/shock_tower_spacers_v2/design_6_hybrid_keylock_v2/` and `cad/top_deck_v1/prototype_4/`).

## Contents

### `shock_tower_spacers_v2/` — Stay-On Shock Tower Adapters (`design_6_hybrid_keylock_v2`)
- **Source:** [`cad/shock_tower_spacers_v2/design_6_hybrid_keylock_v2/`](../shock_tower_spacers_v2/design_6_hybrid_keylock_v2/)
- **Bambu Studio plates:**
  - `all_ready_to_print.3mf` — Front & rear spacers + keybar fitment set
  - `final_print.3mf` — Front & rear spacers only
- **Individual `.step` parts:** `front_spacer.step`, `rear_spacer.step`, and `keybars/` (`front_keybar_1..6` and `rear_keybar_1..6` fit-tuning keybars)
- **Material & layer grid:** PETG, `0.20 mm` initial layer / `0.12 mm` layer height, **0% supports**

### `top_deck_v1_prototype_4/` — Prototype 4 Rev 5 Top Deck & Fixed `12°` Camera Mount
- **Source & full build/fastener/print spec:** [`cad/top_deck_v1/prototype_4/DESIGN_SUMMARY.md`](../top_deck_v1/prototype_4/DESIGN_SUMMARY.md)
- **Bambu Studio plate:** `ready_to_print.3mf` — 2-plate Bambu Lab P2S layout (`p4_rear_rail`, `p4_front_rail`, `p4_camera_mount_12deg`, `p4_honeycomb_deck`)
- **Individual `.step` parts:** `p4_rear_rail.step`, `p4_front_rail.step`, `p4_honeycomb_deck.step`, `p4_camera_mount_12deg.step`
- **Material & layer grid:** PETG, `0.20 mm` initial layer / `0.12 mm` layer height, **0% supports**, captive DIN 985 Nyloc locknuts (`0` heat-set inserts in Prototype 4)

See [`docs/cad_reference_models.md`](../../docs/cad_reference_models.md) for measured chassis coordinates and hardware keep-outs.
