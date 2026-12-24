# Fiesta shock-tower adapters

**Latest Arch fit test** — Print the [25.52 mm front](p01_arch/front_25_52.stl) with the [original 16 mm rear](p01_arch/p01_arch_rear.stl). The [four-ring test](height_test/README.md) gave the best level reading. Confirm the assembled pair with the comparison bar on both sides. The five original designs and their height calculations below describe the earlier prototypes.

Print the revised front deck face down with a 0.20 mm first layer and 0.12 mm subsequent layers (212 total). The fit check assumes PLA. Preview support inside the counterbores and clear the washer seats before fitting. The original screw ledges and insert pockets are retained. [STEP](p01_arch/front_25_52.step) · [Generator](calibrated_arch.py)

Pick one row and print its front and rear STL files in millimetres. Each folder also has editable STEP solids and its own shape generator. The comparison shows the installed orientation, front on the left and rear on the right, with the five pairs stacked for display. Each pair presents four metal threads to the removable top.

[View all five pairs](overview.png)

| Pair | Geometry | Solid volume per pair | What to try |
| --- | --- | ---: | --- |
| [01 Arch](p01_arch/) | Continuous elliptical arch with rounded ends | 18.46 cm³ | Start here for a simple first fit with a continuous load path. |
| [02 Truss](p02_truss/) | A-frame front and shallow triangular rear bays | 15.68 cm³ | Compare diagonal bracing with the arch. Check the short window bridges. |
| [03 Spine](p03_spine/) | Scalloped strap and separate round columns | 13.05 cm³ | Least material. Check flex in the narrow waist and the thin front columns. |
| [04 Frame](p04_frame/) | Twin rails and a cross tie | 21.21 cm³ | Compare twisting under an off-center load. |
| [05 Keel](p05_keel/) | Deep ribbed web with recessed panels | 28.29 cm³ | Try a larger continuous section when weight is secondary. |

Volumes are from the nominal STEP solids. Actual filament use depends on slicing. Strength and fatigue have not been tested.

## Check level before printing

For the revised Arch, use the [current adapter heights](../docs/cad_reference_models.md#arch-adapter-heights) and verify both sides after assembly. The estimates and regeneration instructions below apply only to the original five pairs.

Use the [chassis measurements and keep-outs in section 6](../docs/cad_reference_models.md) with the clipless arches removed. Measure vertically from the **same flat chassis belly datum** to both front boss tops and both rear saddle lands around the recessed holes. Measuring to the bottom of the recess changes the result.

The original five pairs used an estimated 81 mm front seat and 98 mm rear seat. Their **33 mm** front and **16 mm** rear rises targeted 114 mm above the belly. The physical fit test supersedes that estimate for the revised Arch.

If measured values differ, set `front_seat_z` and `rear_seat_z` in [mounts.py](mounts.py) and run `cad run models/mounts.py` from the project root with text-to-cad (tested with 0.11.30). This regenerates all ten STEP and STL files. The target is the higher of 114 mm and rear seat height plus 16 mm. Each rise is target minus its own seat height. The supported input ranges are 80–82 mm front and 96–100 mm rear. Recheck the entire stack if that raises the target. Check side-to-side level separately.

## Print and fit

For the revised Arch, follow the PLA layer settings at the top of this page. The PETG settings, `insert_pilot` parameter and five-pair verification below apply to the original designs. The calibrated generator uses a fixed 4.6 mm pilot. Check insert fit on scrap of the same material.

1. **Print deck face down** as exported. Use PETG, a 0.4 mm nozzle, 0.2 mm layers and solid bolt columns and insert bosses. Preview the annular washer ledges inside the deep counterbores. Remove sagging strands or support before fitting washers. The flat deck face must stay flat.
2. **Dry-fit without forcing screws.** Front hole pitch is 38.4 mm with Ø3.2 mm passages, leaving little tolerance for shrinkage. Check that the front ridge fits the 32 mm opening and the rear pads bear evenly on the saddle. The 45.9 mm rear footprint widens 7.5 mm above the seat. Check shoulder and shock-cap clearance, then cycle the suspension and steering. Check both top faces with a straightedge.
3. **Fit the inserts off the car.** The two outer holes per part are 64 mm apart, centered on the tower screw line. From the underside of each wing, heat-set one M3 × 6 mm, Ø5 mm insert flush. The Ø4.6 mm pilot has an entry flare, a radial melt recess near the buried end and a 2.5 mm retaining roof. Test the actual brass and PETG on scrap first. Adjust `insert_pilot` if needed. Let it cool and check the Ø3.5 mm screw path. Keep heat away from the car.
4. **Fasten the adapters once** through the two inner counterbores per part. Use steel washers that fit the Ø7.8 mm recesses. With 0.5 mm washers, M3 × 25 front and M3 × 18 rear project about 9 and 8.5 mm respectively past the printed seats. Measure usable hole depth and any recess before choosing lengths. The front nylon pilots are untapped. Verify thread compatibility before fitting, start straight by hand and stop if a screw binds or bottoms. Avoid standard anaerobic threadlocker on nylon.
5. **Remove the top using only its four outer M3 screws.** Measure the actual spacing between towers before laying out the top. Allow for gasket compression. For roughly 5 mm of brass engagement, use an under-head screw length equal to the stack above the adapter, including any washer, plus 7.5 mm. Verify tip clearance and even seating.

## Verification limits

Both independent geometry reviews covered all five pairs. The released parts were checked for valid single solids, closed STL meshes, hardware passages, level arithmetic and modeled keep-outs. All passed the CAD tool's general PETG FDM checks for a 256 mm cube build volume. The comparison is a display arrangement. The complete car, moving shocks, clamping force, print tolerances and insert retention still need physical testing.
