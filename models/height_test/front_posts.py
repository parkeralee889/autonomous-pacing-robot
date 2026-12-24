"""Run cad run models/height_test/front_posts.py. Millimetres, contact face down.
Check: cad model dfm ID --build-volume 256x256x256 --nozzle 0.4
"""
from pathlib import Path

import build123d as bd
from bd_materials import plastics
from bd_materials.processes import fdm
from cad import model

CENTER = model.param("middle_height", 24.44, min=23, max=27, unit="mm")
STEP = model.param("height_step", 0.48, min=0.12, max=0.6, unit="mm")


def post(height, count, side, fine=False, layer_height=.12):
    # Same local section as the front branch of models/interface.py, flipped for print.
    z = height - 8
    foot = bd.Pos(0, 0, z + 4) * bd.Cylinder(3.7, 8)
    foot &= bd.Pos(0, side * 1.8, z + 4) * bd.Box(10, 10, 10)
    body = bd.Pos(0, 0, z / 2) * bd.Cylinder(6, z)
    if fine:
        # A continuous flat distinguishes fine gauges even when mixed with the originals.
        body -= bd.Pos(7.2, 0, z / 2) * bd.Box(4, 14, z+2)
    # Shallow V rings identify matched pairs without touching either measuring face.
    for i in range(count):
        c = 3 + 2.2 * i
        v = bd.Plane.XZ * bd.Polygon((6.2, c-.9), (5.4, c), (6.2, c+.9), align=None)
        body -= bd.revolve(v, axis=bd.Axis.Z)
    part = (body + foot) - bd.Pos(0, 0, height/2) * bd.Cylinder(1.6, height+2)
    part = part.solid()
    assert part.is_valid and abs(part.bounding_box().size.Z - height) < 1e-5
    part.label = f"{count} rings {height:.2f} mm {'A' if side == 1 else 'B'}"
    part.material = plastics.pla(process=fdm(layer_height_mm=layer_height))
    part.color = "#168879" if count == 3 else "#347eaf"
    return part


@model
def front_posts():
    posts = []
    for index in range(-2, 3):
        for side in (-1, 1):
            p = post(CENTER + index*STEP, index+3, side)
            posts.append(p.moved(bd.Location((index*18, side*10, 0))))
    return bd.Compound(children=posts)


if __name__ == "__main__":
    file = Path(__file__).resolve()
    plate = front_posts()
    model.export(plate, file.with_suffix(".step"))
    model.export(plate, file.with_suffix(".stl"), tolerance=.01, angle=5)
