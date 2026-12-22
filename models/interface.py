"""Common fixture for all five pairs. Millimetres, local origin at tower seat.

Check: cad model dfm ID --build-volume 256x256x256 --nozzle 0.4
"""
import build123d as bd
from bd_materials import plastics
from bd_materials.processes import fdm


def cylinder(y, radius, start, end):
    return bd.Pos(0, y, (start + end) / 2) * bd.Cylinder(radius, end - start)


def taper(y, r0, r1, start, end):
    return bd.Pos(0, y, (start + end) / 2) * bd.Cone(r0, r1, end - start)


def adapter(core, front, h, pilot, name, color):
    """Cut in vehicle coordinates, then flip about Y for printing, deck face down."""
    station = 19.2 if front else 19.215
    land = 15.5 if front else 9.0  # washer rests here, measured from nylon
    part = core
    for side in (-1, 1):
        y = side * station
        if front:
            # D flats leave the full 32 mm channel over the front ridge.
            foot = cylinder(y, 3.7, 0, 8) & (bd.Pos(0, side*21, 4) * bd.Box(10, 10, 10))
        else:
            # Spread the seat over the rim of the recessed pocket, inside the shoulders.
            foot = cylinder(y, 4.75, 0, 7.5) & (bd.Pos(0, 0, 4) * bd.Box(12, 45.9, 10))
        part = part + foot
        part = part - cylinder(y, 1.6 if front else 1.7, -1, land + .1)
        part = part - cylinder(y, 3.9, land, h+1)
        # A small flare on each build-plate opening accommodates first-layer spread.
        part = part - taper(y, 3.9, 4.25, h-.35, h)

        # Insert from below. Through clearance continues through the retaining roof.
        y = side * 32
        part = part - cylinder(y, 1.75, h-8.5, h+1)
        part = part - cylinder(y, pilot/2, h-8.6, h-2.5)
        part = part - taper(y, 1.75, 2.1, h-.35, h)
        part = part - taper(y, pilot/2 + .4, pilot/2, h-8.5, h-8.1)
        # A radial melt reservoir at the buried tip leaves the roof intact.
        # In print orientation it narrows back to the pilot over 0.8 mm.
        part = part - cylinder(y, 2.9, h-3.1, h-2.5)
        part = part - taper(y, pilot/2, 2.9, h-3.9, h-3.1)

    part = bd.Pos(0, 0, h) * bd.Rot(0, 180, 0) * part
    assert part.is_valid and len(part.solids()) == 1
    bb = part.bounding_box()
    assert abs(bb.min.Z) < .0001 and abs(bb.max.Z - h) < .0001
    assert bb.size.X <= 16.0001 and bb.size.Y <= 78.0001
    part.label = name + (" front" if front else " rear")
    part.material = plastics.petg(process=fdm(layer_height_mm=.2))
    part.color = color
    return part
