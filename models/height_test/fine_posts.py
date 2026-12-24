"""Run cad run models/height_test/fine_posts.py. Dimensions in mm.
Check: cad model dfm ID --build-volume 256x256x256 --nozzle 0.4
"""
from pathlib import Path

import build123d as bd
from cad import model
from front_posts import post

FIRST_LAYER = 0.20
LAYER = 0.12
REFERENCE_LAYERS = 211  # 25.40 mm including the first layer


@model
def fine_posts():
    parts = []
    for i in range(-2, 5):
        for side in (-1, 1):
            gauge = post(FIRST_LAYER + (REFERENCE_LAYERS - 1 + i) * LAYER, i + 3, side,
                         fine=True, layer_height=LAYER)
            parts.append(gauge.moved(bd.Location((18 * (i-1), 10 * side, 0))))
    return bd.Compound(children=parts)


if __name__ == "__main__":
    file = Path(__file__).resolve()
    plate = fine_posts()
    model.export(plate, file.with_suffix(".step"))
    model.export(plate, file.with_suffix(".stl"), tolerance=.01, angle=5)
