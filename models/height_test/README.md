# Front-to-rear height test

**Fit result:** The four-ring fine pair (25.52 mm) gave the best level reading with the original 16 mm Arch rear. This selects a front rise for the [revised Arch](../p01_arch/front_25_52.stl). Confirm level with the full adapter installed on both sides. The test measured relative fit and did not establish absolute tower heights.

Print one [comparison bar](height_bar.stl) and move it between the left and right sides of the [Arch pair](../p01_arch/). The [STEP file](height_bar.step) and [generator](height_bar.py) are also available.

The 343 × 14 × 8 mm bar extends 10 mm beyond each hole center. Its two round Ø3.5 mm holes are 323 mm apart, the midpoint of the estimate in [section 6 of the chassis reference](../../docs/cad_reference_models.md). Use the outer deck holes, 32 mm to either side of the car centerline. The inner holes fasten the adapters to the towers.

## Print and check

1. Center the STL flat at its supplied 45° angle on the P2S. Use 100% scale, no supports or brim. Preview the corners and purge lines before printing. Let the bar cool flat and check for rocking on a flat surface.
2. Try an M3 screw through each hole off the car first. Check for a lip at the first layer if it catches. Check the printed spacing with a long steel rule. Measure between the same edges of the holes or two equal pins. Record this number so shrinkage does not get mistaken for a chassis error.
3. Rest the bar on the bare adapter tops without gaskets. Align one hole and look through the other. With inserts fitted, try starting both M3 screws loosely by hand. Without inserts, use smooth pins or sight through the holes. If the second hole misses, record whether the car's hole falls toward the end or toward the middle. Avoid pulling the towers together. Repeat on the opposite side.

## Compare heights

Support the flat chassis belly on equal rigid blocks on one flat surface, clear of the front kick-up, with all wheels unloaded. Check the belly is parallel to the surface. Even a small tilt can bias both readings in the same direction.

Remove the screws for this check. A tilted bar can touch both ends. Measure vertically from the same surface to the top of the bar directly beside each hole, using light contact. Keep clear of the unsupported middle. If the screw holes are misaligned, center the ends over the pads for this step. Turn the bar end for end and repeat to detect a thickness difference or warp.

| Side | Front (mm) | Rear (mm) | Front minus rear (mm) | Hole alignment |
| --- | ---: | ---: | ---: | --- |
| Left | | | | |
| Right | | | | |

For a positive difference, try a measured shim of that thickness under the rear end and repeat. If the two sides disagree beyond the repeat readings, check seating and chassis support before changing both front feet together.

With the printed rear unchanged, subtract the front-minus-rear difference from the current front rise. The first readings of 179.94 mm front and 171.1–171.7 mm rear suggest a **24.16–24.76 mm front rise** from the tower seat to the deck face. This is a trial range. The small locating feet that fit the tower stay the same.

## Try the front posts

Print the [ten posts](front_posts.stl) as arranged, wide ends down, at 100% scale with a 0.20 mm first layer and fixed 0.12 mm layers thereafter. Each step is four layers. Measure each cooled pair and record actual heights.

| Rings per post | Nominal height (mm) |
| ---: | ---: |
| 1 | 23.48 |
| 2 | 23.96 |
| 3 | 24.44 |
| 4 | 24.92 |
| 5 | 25.40 |

Leave the rear Arch in place. Replace the front Arch with the three-ring pair, narrow ends down and flats facing each other. The lower 8 mm reproduces the [front Arch feet](../interface.py). The depth of the recess in the car is unknown. Check both posts seat fully without rocking.

Move the bar **inward** to rest on one post and the rim around the corresponding inner rear tower screw opening. Check the rear screw head is below the rim. Rest the bar loose for this height test. The posts have straight bores without the Arch washer ledges. Use the original Arch pair for the outer screw spacing test.

Measure both sides as above. If the front reads high, try fewer rings. If low, try more. [Editable solids](front_posts.step)

## Refine the 25.40 mm result

The original five-ring pair came closest to level. It was the tallest tested, so the [fine set](fine_posts.stl) includes four taller pairs and two shorter ones. A long flat on the wide body identifies the fine set. The narrow locating feet are unchanged.

For this set, use **0.20 mm for the initial layer and 0.12 mm for subsequent layers**. Keep variable layer height off, use 100% scale, and print wide ends down as supplied. In the sliced preview, one pair should finish on each layer from 209 through 215.

| Fine set rings | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Height (mm) | 25.16 | 25.28 | 25.40 | 25.52 | 25.64 | 25.76 | 25.88 |
| Layers | 209 | 210 | 211 | 212 | 213 | 214 | 215 |

Start with three rings to repeat the original result. Try two and four rings to check which direction improves level. If the level cannot distinguish adjacent pairs, measure the ends directly and repeat after reseating. Record the actual printed heights and the remaining difference on each side before selecting a final rise.

[Fine set source](fine_posts.py) · [STEP](fine_posts.step)
