"""Compare the two p01 arch tops along one side. Dimensions in mm.

Run: cad run models/height_test/height_bar.py
Check: cad model dfm ID --build-volume 256x256x256 --nozzle 0.4
"""
from pathlib import Path

import build123d as bd
from bd_materials import plastics
from bd_materials.processes import fdm
from cad import model


# M4a in docs/cad_reference_models.md is an estimate. Use the same Y at both ends.
PITCH = model.param("insert_pitch", 323.0, min=315, max=330, unit="mm")
BORE = model.param("m3_clearance", 3.5, min=3.2, max=3.8, unit="mm")
WIDTH = 14.0
THICKNESS = 8.0
END_ALLOWANCE = 10.0  # hole center to tip


@model
def height_bar():
    length = PITCH + 2 * END_ALLOWANCE
    profile = bd.SlotOverall(length, WIDTH)
    for x in (-PITCH / 2, PITCH / 2):
        profile -= bd.Pos(x, 0) * bd.Circle(BORE / 2)
    bar = bd.extrude(profile, amount=THICKNESS)
    assert bar.is_valid and len(bar.solids()) == 1
    assert abs(bar.bounding_box().size.X - length) < 1e-4

    # The two inner wires on the top face are the gauge datums.
    holes = bar.faces().sort_by(bd.Axis.Z)[-1].inner_wires()
    assert len(holes) == 2
    centers = sorted(hole.bounding_box().center().X for hole in holes)
    assert abs(centers[1] - centers[0] - PITCH) < 1e-4
    assert all(abs(hole.bounding_box().size.X - BORE) < 1e-4 for hole in holes)

    bar = bd.Rot(0, 0, -45) * bar
    box = bar.bounding_box()
    assert abs(box.min.Z) < 1e-4 and max(box.size.X, box.size.Y) < 256
    bar.label = "Front to rear height bar"
    bar.color = "#3182aa"
    bar.material = plastics.pla(process=fdm(layer_height_mm=0.12))
    return bar


if __name__ == "__main__":
    file = Path(__file__).resolve()
    bar = height_bar()
    model.export(bar, file.with_suffix(".step"))
    model.export(bar, file.with_suffix(".stl"), tolerance=0.01, angle=5)
