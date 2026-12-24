"""Run cad run models/calibrated_arch.py to build the four-ring Arch front.
Check: cad model dfm ID --build-volume 256x256x256 --nozzle 0.4
"""
from pathlib import Path

from bd_materials import plastics
from bd_materials.processes import fdm
from cad import model
from interface import adapter
from p01_arch.design import body


@model
def calibrated_arch():
    height = 25.52
    part = adapter(body(True, height), True, height, 4.6, "Arch 25.52", "#168879")
    part.material = plastics.pla(process=fdm(layer_height_mm=.12))
    return part


if __name__ == "__main__":
    output = Path(__file__).parent / "p01_arch" / "front_25_52"
    front = calibrated_arch()
    model.export(front, output.with_suffix(".step"))
    model.export(front, output.with_suffix(".stl"), tolerance=.01, angle=5)
