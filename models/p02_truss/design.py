"""Faceted tower posts with a deep front A-truss and shallow rear Warren truss."""
import build123d as bd


def _pad(outline, bottom, top):
    face = bd.Polygon(*outline, align=None)
    return bd.Pos(0, 0, bottom) * bd.extrude(face, amount=top-bottom, dir=(0, 0, 1))


def _web(profile, half_depth):
    face = bd.Plane.YZ * bd.Polygon(*profile, align=None)
    return bd.extrude(face, amount=half_depth, both=True)


def body(front, h):
    """Installed orientation. The shared interface adds feet and drills the posts."""
    station = 19.2 if front else 19.215
    base = 8 if front else 7.5
    chord = 3.2 if front else 2.5
    t = h - chord
    inner = station - 5.7

    # Octagonal columns keep 1.8 mm or more around the counterbores.
    post = _pad([(x, station+y) for x, y in (
        (5.7, -3.5), (5.7, 3.5), (3.5, 5.7), (-3.5, 5.7),
        (-5.7, 3.5), (-5.7, -3.5), (-3.5, -5.7), (3.5, -5.7)
    )], base, h)
    wing = _pad([
        (5.7, station), (5.7, 23.5), (7, 26.5), (7, 34.8),
        (2.8, 39), (-2.8, 39), (-7, 34.8), (-7, 26.5),
        (-5.7, 23.5), (-5.7, station)
    ], h-8.5, h)
    end = post + wing
    cap = bd.Pos(0, 0, h-chord/2) * bd.Box(9.6, 2*station, chord)

    # Lay out one half in side elevation. Printed deck down, each window
    # closes with a 1.2 mm bridge while keeping the sides self-supporting.
    bridge = 1.2
    if front:
        slope = (t-base) / (12.6-0.7)
        underside = [(0.7, t), (12.6, base), (inner, base)]
        tip = t - (inner-bridge-4.95)*slope
        window = [(4.95, t), (inner, t), (inner, tip), (inner-bridge, tip)]
    else:
        # Two short V bays keep the diagonals steep at just 8.5 mm of rise.
        underside = [(0.7, t), (5.6, base), (8.85, base), (inner, t-1)]
        slope = (t-base-2.25) / 3.35
        tip = base + 2.25 + slope*bridge/2
        window = [(3.45, t), (10.15, t), (6.8+bridge/2, tip), (6.8-bridge/2, tip)]
    outline = underside + [(inner, t+0.5)]
    web = _web(outline + [(-y, z) for y, z in reversed(outline)], 3)
    opening = _web(window, 4)
    corners = [e for e in opening.edges().filter_by(bd.Axis.X) if abs(e.center().Z-t) < 1e-5]
    opening = bd.fillet(corners, 1.15 if front else 0.6)
    web = web - [opening, bd.mirror(opening, about=bd.Plane.XZ)]
    return cap + web + end + bd.mirror(end, about=bd.Plane.XZ)
