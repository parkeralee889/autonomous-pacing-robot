"""Build matched pairs and a comparison in installed orientation.

Run from the repository root with 'cad run models/mounts.py'.
"""
from pathlib import Path

import build123d as bd
from cad import model

from interface import adapter
from p01_arch.design import body as p01_arch
from p02_truss.design import body as p02_truss
from p03_spine.design import body as p03_spine
from p04_frame.design import body as p04_frame
from p05_keel.design import body as p05_keel

# Both seat heights must be measured from the same flat belly datum.
FRONT = model.param("front_seat_z", 81.0, min=80, max=82, unit="mm")
REAR = model.param("rear_seat_z", 98.0, min=96, max=100, unit="mm")
PILOT = model.param("insert_pilot", 4.6, min=4.5, max=4.7, unit="mm")
# Raise both equally if needed to preserve the rear shoulder clearance.
LEVEL = max(114.0, REAR + 16)
F = LEVEL - FRONT
R = LEVEL - REAR


@model
def p01_arch_front():
    return adapter(p01_arch(True, F), True, F, PILOT, "01 arch", "#3182aa")


@model
def p01_arch_rear():
    return adapter(p01_arch(False, R), False, R, PILOT, "01 arch", "#3182aa")


@model
def p02_truss_front():
    return adapter(p02_truss(True, F), True, F, PILOT, "02 truss", "#e48140")


@model
def p02_truss_rear():
    return adapter(p02_truss(False, R), False, R, PILOT, "02 truss", "#e48140")


@model
def p03_spine_front():
    return adapter(p03_spine(True, F), True, F, PILOT, "03 spine", "#339581")


@model
def p03_spine_rear():
    return adapter(p03_spine(False, R), False, R, PILOT, "03 spine", "#339581")


@model
def p04_frame_front():
    return adapter(p04_frame(True, F), True, F, PILOT, "04 frame", "#8975bd")


@model
def p04_frame_rear():
    return adapter(p04_frame(False, R), False, R, PILOT, "04 frame", "#8975bd")


@model
def p05_keel_front():
    return adapter(p05_keel(True, F), True, F, PILOT, "05 keel", "#496586")


@model
def p05_keel_rear():
    return adapter(p05_keel(False, R), False, R, PILOT, "05 keel", "#496586")


@model
def comparison():
    """Exploded display only. Rows are pairs, with the deck faces coplanar."""
    parts = []
    pairs = [
        (p01_arch_front().shape, p01_arch_rear().shape),
        (p02_truss_front().shape, p02_truss_rear().shape),
        (p03_spine_front().shape, p03_spine_rear().shape),
        (p04_frame_front().shape, p04_frame_rear().shape),
        (p05_keel_front().shape, p05_keel_rear().shape),
    ]
    for row, pair in enumerate(pairs):
        for col, item in enumerate(pair):
            part = bd.Pos(0, (col - .5)*90, -row*43) * bd.Rot(0, 180, 0) * item
            part.label = item.label
            part.color = item.color
            parts.append(part)
    return bd.Compound(children=parts, label="Front and rear adapters")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    for folder, front, rear in [
        ("p01_arch", p01_arch_front, p01_arch_rear),
        ("p02_truss", p02_truss_front, p02_truss_rear),
        ("p03_spine", p03_spine_front, p03_spine_rear),
        ("p04_frame", p04_frame_front, p04_frame_rear),
        ("p05_keel", p05_keel_front, p05_keel_rear),
    ]:
        for end, make in (("front", front), ("rear", rear)):
            file = root / folder / (folder + "_" + end)
            model.export(make(), file.with_suffix(".step"), file.with_suffix(".stl"))
    comparison()

