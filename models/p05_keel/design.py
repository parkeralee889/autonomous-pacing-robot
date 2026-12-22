"""Twin recessed bays leave an I-section with a central transverse stiffener."""
import build123d as bd


def _bay(front, base, h):
    """One open pocket on the +X face. Dimensions are in installed coordinates."""
    # The lower flange grows outwards as the print rises from the deck.
    # Give its underside 1.2 mm of rise per mm of run, including at the mitres.
    depth, flange, top_slope = (6, 2.4, .55) if front else (2.8, 1.4, .25)

    def profile(inset):
        inside = 1.4 + .24 * inset
        outside = 13.4 - .24 * inset
        low = base + flange + 1.2 * inset
        high = h - flange - top_slope * inset
        bevel = (3.8 - .4 * inset) if front else (1.6 - .4 * inset)
        assert high - low > 2 * bevel
        plane = bd.Plane.YZ.offset(8 - inset)
        return plane * bd.Polygon(
            (inside + bevel, low), (outside - bevel, low),
            (outside, low + bevel), (outside, high - bevel),
            (outside - bevel, high), (inside + bevel, high),
            (inside, high - bevel), (inside, low + bevel),
            align=None,
        )

    return bd.loft([profile(-.5), profile(depth)], ruled=True)


def body(front, h):
    """Full-depth screw ends, continuous web and two 8.5 mm insert wings."""
    base = 8 if front else 7.5
    cap = h - 8.5
    beam = bd.extrude(bd.Plane.XY.offset(cap) * bd.RectangleRounded(16, 78, 6), 8.5)
    if cap > base:
        # Ends stop at |Y| = 25.5, leaving 6.5 mm to each insert axis.
        post = bd.Plane.XY.offset(base) * bd.RectangleRounded(16, 51, 4.5)
        beam += bd.extrude(post, cap - base)

    bay = _bay(front, base, h)
    pair = beam - bay - bd.mirror(bay, about=bd.Plane.XZ)
    return pair - bd.mirror(bay, about=bd.Plane.YZ) - bd.Rot(0, 0, 180) * bay
