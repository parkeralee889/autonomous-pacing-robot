"""Continuous arch, installed frame. Dimensions in mm."""

import build123d as bd


def _capsule(half_pitch, low, high):
    outline = bd.SlotCenterToCenter(2 * half_pitch, 14, rotation=90)
    return bd.Pos(0, 0, low) * bd.extrude(outline, amount=high - low)


def body(front, h):
    """An elliptic intrados and a waisted deck rail, printed deck face down."""
    seat = 8.0 if front else 7.5
    wing = h - 8.5
    rail = _capsule(32, wing, h)
    if wing > seat:
        # R7 ends at ±25 leave 1 mm beyond the insert tooling circle.
        rail += _capsule(18, seat, wing)

    # Tangent quartic blends both shoulders into a 7.5 mm deep central rib.
    # At |Y| >= 14 the half-depth stays above 6 mm around the tower bores.
    edge = bd.Bezier((7, -18), (7, -9), (7 - 3.25 * 8 / 3, 0),
                     (7, 9), (7, 18))
    outside = bd.Polyline((7, 18), (10, 18), (10, -18), (7, -18))
    relief = bd.Pos(0, 0, seat - 1) * bd.extrude(
        bd.make_face([edge, *outside.edges()]), amount=h - seat + 2,
        dir=(0, 0, 1),
    )
    rail -= [relief, bd.mirror(relief, about=bd.Plane.YZ)]

    # The same 5 mm crown thickness sets the rise for either end.
    opening = bd.Plane.YZ * bd.Pos(0, seat) * bd.Ellipse(13.3, h - seat - 5)
    arch = rail - bd.extrude(opening, amount=9, both=True)
    return arch.solid()
