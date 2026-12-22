"""Twin fore and aft rails with a central tie. Installed coordinates in mm."""
import build123d as bd


def _pad(depth, width, radius, low, high):
    profile = bd.RectangleRounded(depth, width, radius)
    return bd.Pos(Z=low) * bd.extrude(profile, amount=high - low)


def body(front, h):
    """Open ladder frame, with the deck face as the first printed layer."""
    base = 8.0 if front else 7.5
    wing = h - 8.5
    frame = _pad(15.6, 78, 4.4, wing, h)
    if wing > base:
        # The lower shoulders stop 6.6 mm inboard of each insert axis.
        frame += _pad(15.6, 50.8, 3.8, base, wing)

    # Each through-window leaves two 3.2 mm rails and half the 3.2 mm
    # centre tie. The end walls are >= 5.6 mm from the tower screw axes.
    window = _pad(9.2, 12, 2.4, base - 1, h + 1)
    frame -= [bd.Pos(Y=y) * window for y in (-7.6, 7.6)]

    # Both rails deepen into gussets towards the posts. Rounding the
    # inside knees eases the transition into the constant-depth span.
    crown = h - (6.0 if front else 5.0)
    knee = 4.6 if front else 8.6
    profile = bd.Plane.YZ * bd.Polygon(
        (-12.8, base - 1), (12.8, base - 1), (12.8, base),
        (knee, crown), (-knee, crown), (-12.8, base), align=None,
    )
    opening = bd.extrude(profile, amount=9, both=True)
    knees = [edge for edge in opening.edges().filter_by(bd.Axis.X)
             if abs(edge.center().Z - crown) < 1e-5]
    opening = bd.fillet(knees, 2.4 if front else 1.6)
    return (frame - opening).solid()
