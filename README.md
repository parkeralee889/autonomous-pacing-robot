# Autonomous Track & Field Pacing Robot

> Work in progress — autonomous 1/10-scale ground vehicle for pacing runners around a 400 m track.

## Shock Tower Height Test

The blue front shock tower sits lower than the rear tower, so the front support needs to be taller to keep the deck level. The top of the blue shock towers had an ambiguous surface. This made it difficult to get a clean measurement for the height of the blue shock towers with my digital calipers. On top of that, the body of the rc car made it difficult to get my digital calipers a good position to take the measurements. I created a rough measurement with my digital calipers to start, then I modeled a prototype model to measure my inaccuracy. My first 33 mm front support overcompensated. With the chassis resting on a stack of books, I used digital calipers to measure both support tops from the same surface. The front sat about 8.5 mm higher than the rear.

I kept the 16.00 mm rear support fixed and tested pairs of printed front spacers in 0.48 mm increments. The tallest pair, 25.40 mm, came closest to level, so I tested heights on either side in 0.12 mm increments, one print layer at a time. The level showed the [best fit](./docs/cad_reference_models.md#shock-tower-mounting-heights) at 25.52 mm, making the front support 9.52 mm taller than the rear.

## Project Docs
- [PLAN.md](./PLAN.md) — Project overview, roadmap, and repository architecture
- [Raspberry Pi software plan](./docs/raspberry_pi.md) — Lane detection, steering, pace control, and manual takeover
- [docs/car_mechanical_bom.md](./docs/car_mechanical_bom.md) — Mechanical & power BOM
- [docs/electronics_bom.md](./docs/electronics_bom.md) — Electronics, compute & wiring BOM
- [docs/cad_reference_models.md](./docs/cad_reference_models.md) — CAD envelopes & measured `#74154-4` specs
