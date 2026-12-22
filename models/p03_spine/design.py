"""Scalloped spine. Coordinates are relative to the tower seat, in mm."""

from math import sqrt

import build123d as bd


def _outline(pitch, post, strap):
    """A continuous chain of tangent circular arcs around the screw axes."""
    waist = 3.25
    # The central concave arc touches the two posts and passes through
    # (waist, 0). Locate the contact points along the lines of centres.
    centre = (pitch**2 - (post - waist)**2) / (2 * (post - waist))
    t = post / (centre - waist + post)
    ax, ay = t * centre, (1 - t) * pitch
    # A smaller reverse curve between each post and its end lobe.
    end_y, spacing = 32.0, 11.0
    blend = spacing - post
    dy = (end_y - pitch) / 2
    dx = sqrt(spacing**2 - dy**2)
    bx, by = dx * post / spacing, pitch + dy * post / spacing
    cx, cy = bx, end_y - dy * post / spacing

    arcs = []
    for s in ((1, -1) if strap else (1,)):
        def arc(start, middle, end):
            pts = [(s * x, s * y) for x, y in (start, middle, end)]
            arcs.append(bd.ThreePointArc(*pts))

        if strap:
            arc((ax, ay), (post, pitch), (bx, by))
        arc((bx, by), (dx - blend, pitch + dy), (cx, cy))
        arc((cx, cy), (0, end_y + post), (-cx, cy))
        arc((-cx, cy), (blend - dx, pitch + dy), (-bx, by))
        if strap:
            arc((-bx, by), (-post, pitch), (-ax, ay))
            arc((-ax, ay), (-waist, 0), (-ax, -ay))
        else:
            arc((-bx, by), (0, pitch - post), (bx, by))

    return bd.make_face(arcs)


def body(front, h):
    """Flat dogbone strap over two separate round turrets."""
    pitch, base = (19.2, 8.0) if front else (19.215, 7.5)
    depth = 4.8
    lip = h - 8.5
    spine = bd.Pos(Z=h-depth) * bd.extrude(_outline(pitch, 7.0, True), amount=depth)
    # Inset each successive layer by 0.8 mm so the lobes meet a flat
    # shoulder, avoiding feather edges at tangent transitions.
    lobe = bd.Pos(Z=lip) * bd.extrude(_outline(pitch, 6.2, False), amount=8.5 - depth)
    if lip > base:
        lobe += bd.Pos(0, pitch, (base + lip) / 2) * bd.Cylinder(5.4, lip - base)
    spine += lobe
    spine += bd.mirror(lobe, about=bd.Plane.XZ)
    return spine.solid()
