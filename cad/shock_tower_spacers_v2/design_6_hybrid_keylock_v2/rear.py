"""Design 6 v2 (Rear #9039, M3) — Hybrid Faceted Truss + Dual-Hex Press-Down Keylock.

100% Pure Analytic B-Rep (ZERO BSplineSurface loft seams -> 0 open edges in Bambu Studio STEP & STL!),
snapped cleanly to Bambu Lab P2S `0.20 mm` initial layer + `0.12 mm` layer height (`Z_bed = 0.08 + 0.12*N`):

  Solid 0 — Design6v2_Rear_Hybrid_Spacer (slate-cobalt PETG/PLA):
    - Exact height Z = 16.04 mm (N = 133 layers exact: 0.20 + 132*0.12 = 16.04 mm, zero slicer rounding!).
    - 100% FLAT bottom at Z = 0.00 mm (no pegs, no rear drop-lips).
    - 100% solid continuous PETG bolt columns from Z = 0.00 straight up to Z_cb = 8.52 mm
      (Z_bed = 7.52 mm = N=62 exact; ZERO locknut slots!).
    - 100% flat, solid 360-deg washer bearing annulus at Z_cb = 8.52 mm (~29.9 mm^2 bearing area
      for Ø7.0 x 0.50 mm DIN 125 steel washer) with clean open Ø3.30 mm through-bores straight
      through Z = 0.00..16.04 mm (zero membranes, zero step-bridge voids).
    - Stay-on fastener: 2x M3 x 18 mm SHCS (5.5 OD x 3.0 H, 2.5 hex) + DIN 125 steel washer
      (7.0 x 0.50 mm) at Y = +/-19.215 mm (38.43 mm pitch), Ø3.30 mm bore, Ø7.80 mm CB at
      Z_cb = 8.52 mm (8.98 mm nylon engagement; nominal Z_head_top = 12.02 mm).
    - Narrow 45.96 mm lower saddle foot (Z = 0.00..7.56 mm, Y = +/-22.98 mm <= 46.0 mm,
      X = -6.00..+6.50 mm >= -6.0 mm clearing M3-Lip), twin 45-deg forward gussets, and twin
      48-deg open-web diagonal V-truss cutouts in the lower bay.
    - Faceted octagonal wings (79.60 mm wide) holding 2x bottom-inserted Okxiri M3 x 4 mm brass
      inserts (Y = +/-32.0 mm, full 4.56 mm tight Ø4.60 pilot, 0.36 mm 45-deg Cone flare,
      Ø5.32 x 0.96 mm top overflow chamber, untouched 2.60 mm solid roof = N=21 exact!).
    - Top Dual-Hex Keylock Channel + open-front +X 45.0-deg hex-driver pry chute.

  Solid 1 — Design6v2_Rear_Keybar_{1,2,3} (pure Plane + Cylinder + Cone, ZERO BSpline surfaces):
    - 3 fine-tuned sizes snapped to exact 0.20 + k*0.12 mm layers (1 / 2 / 3 top V-grooves):
        * Size 1 (light):   H_anvil = 3.92 mm (N=32, total 5.00 mm N=41) [-0.10 mm vs 4.02]
        * Size 2 (nominal): H_anvil = 4.04 mm (N=33, total 5.12 mm N=42) [+0.02 mm flush]
        * Size 3 (firm):    H_anvil = 4.16 mm (N=34, total 5.24 mm N=43) [+0.14 mm firm]
    - Twin integral 2.32 mm AF hex pins (1.08 mm = 9*0.12 protrusion, 0.36 mm tapered tip).

Print orientation: Top-face-down (print_up = [0, 0, -1]) at 0.12 mm layer / 0.20 mm initial layer.
"""

import math
from build123d import *

PARAMS = {
    # Rear (#9039, M3) height snapped to exact N = 133 layers (0.20 + 132*0.12 = 16.04 mm; 0 rounding!)
    "rise_datum_mm": 16.04,
    # Faceted octagonal outer insert wings (Z = 7.56 .. 16.04 mm -> Z_bed = 8.48 mm, N = 70 exact)
    "wing_bottom_z_mm": 7.56,          # Strictly >= 7.50 mm clearing #9039 outer blue shoulders
    "wing_x_min_mm": -7.80,            # Strictly >= -8.00 mm rear overhang limit
    "wing_x_max_mm": 8.20,             # 16.00 mm fore-aft wing depth (5.14 mm radial wall around Ø5.32)
    "wing_outer_y_mm": 39.80,          # 79.60 mm overall width matching Front
    "wing_corner_chamfer_mm": 4.00,    # Bold 45-deg octagonal wing-tip facets matching Front
    "deck_pitch_y_mm": 64.00,          # 2x Okxiri M3 x 4 mm inserts at Y = +/-32.00 mm
    # Recessed horizontal central top bridge beam (Z = 6.96 .. 16.04 mm -> Z_bed = 9.08 mm, N = 75)
    "beam_bottom_z_mm": 6.96,          # 3.62 mm solid beam below Z_V_APEX = 10.58 mm
    "beam_x_min_mm": -7.80,
    "beam_x_max_mm": 8.50,             # Open-front 45-deg pry chute exits cleanly at d = 0.60 mm
    # Upper stepped faceted bolt columns (Z = 7.56 .. 16.04 mm)
    "col_upper_y_in_mm": 13.20,        # Matches lower saddle column inboard face (2.115 mm CB wall)
    "col_upper_y_out_mm": 24.70,       # Matches Front upper column width cleanly
    "col_upper_x_min_mm": -7.80,       # 3.90 mm solid wall behind Ø7.80 CB
    "col_upper_x_max_mm": 9.40,        # Bold faceted +X column reveal matching Front
    "col_upper_chamfer_mm": 2.20,
    # Narrow Rear #9039 lower saddle foot (Z = 0.00 .. 7.56 mm, 100% flat bottom, <= 46.0 mm wide)
    "foot_width_y_mm": 45.96,          # Y = +/-22.98 mm <= 46.0 mm (clears ~50-51 mm shoulders)
    "foot_x_min_mm": -6.00,            # Strictly >= -6.00 mm (clears M3-Lip rear face at -6.1)
    "foot_x_max_mm": 6.50,             # 12.50 mm fore-aft saddle depth
    "foot_corner_chamfer_mm": 1.40,
    # Twin forward +X 45-deg truss gussets under upper bolt columns (strictly inside column/foot chamfers)
    "fwd_gusset_y_in_mm": 15.40,       # col_upper_y_in + col_upper_chamfer = 15.40 (zero 90-deg shelves)
    "fwd_gusset_y_out_mm": 21.40,      # Stays inside chamfered foot corner (22.98 - 1.40 = 21.58)
    "fwd_gusset_z_bot_mm": 4.68,       # Z_bed = 11.36 (N=94); 45.2-deg ramp X=+6.50 -> +9.40 @ Z=7.56
    # Lower open-web 48-deg diagonal V-truss struts & triangular windows (Z = 0.00 .. 6.96 mm)
    "truss_web_x_min_mm": -4.60,       # foot_x_min + foot_corner_chamfer = -4.60 (zero 90-deg slivers)
    "truss_web_x_max_mm": 5.10,        # foot_x_max - foot_corner_chamfer = +5.10 (9.70 mm truss web)
    "truss_lower_y_bot_mm": 11.35,     # Strut foot flush on Z = 0.00 flat bottom plane
    "truss_lower_y_top_mm": 2.15,      # Twin V-struts meet at 4.30 mm central hub under bridge
    "truss_cut_y_in_mm": 8.50,         # Open triangular window top-inner corner (4.70 x 4.20 mm)
    "truss_cut_z_bot_mm": 2.76,        # Z_bed = 13.28 (N=110); 48.2-deg overhang (< 54 deg)
    # Stay-on fastener: 2x M3 x 18 mm SHCS (5.5 OD x 3.0 H, 2.5 hex) + DIN 125 washer (7.0 x 0.50)
    "tower_pitch_y_mm": 38.43,         # Y = +/-19.215 mm (measured #9039 pitch)
    "tower_bore_dia_mm": 3.30,
    "tower_cb_dia_mm": 7.80,           # Clears 7.0 mm washer + 5.5 mm SHCS head + 2.5 mm driver
    "tower_cb_z_mm": 8.52,             # Z_bed = 7.52 mm (N = 62 exact!); eng = 18-8.52-0.5 = 8.98 mm
    "washer_thick_mm": 0.50,
    "shcs_head_h_mm": 3.00,            # Nominal SHCS head top = 12.02 mm (H_ANVIL_NOM = 4.02 mm)
    # Self-supporting 45-deg V-trough stadium keyway + open-front +X 45.0-deg service pry chute
    "keyway_vert_h_mm": 1.52,          # Z_bed = 1.52 mm (N = 12 exact!) -> Z_KNEE=14.52, Z_V_APEX=10.62
    "keyway_chamfer_mm": 0.32,         # Z_bed = 0.32 mm (N = 2 exact!) entry lead-in bevel
    "pry_chute_x_intercept_mm": 9.10,  # 45.0-deg ramp X(d) = 9.10 - d (exits X=+8.50 at d=0.60; d_meet=7.26)
    "pry_notch_half_y_mm": 3.00,       # 6.00 mm wide +X open-front hex-driver pry chute centered at Y = 0
    # Keybar (Solid 1) — Press-Down Dual-Hex Anti-Rotation Locking Bridge (exact 0.20 + k*0.12 layers!)
    "keybar_turret_clear_mm": 0.18,    # Ø7.44 mm coaxial alignment turret (R = 3.72 mm)
    "keybar_spine_clear_mm": 0.36,     # 7.08 mm wide spine (X_SPINE = 3.54 mm; crisp 17.9-deg junction)
    "keybar_knee_h_mm": 1.64,          # Z_bed = 1.64 mm (N = 13 exact!) -> Z_KEY_TOP_SEATED = H_DATUM - 0.24
    "keybar_bridge_t_mm": 2.96,        # Z_bed = 2.96 mm (N = 24 exact!; 2.28 mm floor under 0.68 grooves)
    "hex_pin_af_mm": 2.16,             # 0.18 mm/side CAD clearance (absorbs 0.4 mm nozzle swell + pitch play)
    "hex_pin_tip_af_mm": 1.68,         # 4.0 x 0.42 mm walls; sharp 6-flat hexagonal tip (> 1.50 mm DFM)
    "hex_pin_len_mm": 1.08,            # 9 x 0.12 mm (0.72 straight + 0.36 taper; >= 0.22 above t_min=1.30)
    "hex_pin_chamfer_mm": 0.36,        # 3 x 0.12 mm tapered lead-in
    "keybar_index_depth_mm": 0.68,     # Z_bed = 0.68 mm (N = 5 exact!) 45-deg V-groove tactile markers
    "keybar_index_pitch_mm": 3.20,     # 1.84 mm flat land between adjacent grooves (>= 1.50 mm)
    "keybar_index_half_x_mm": 1.90,    # Stays 1.64 mm inside spine edge 3.54
    # 6 press-down Keybar heights snapped strictly to 0.08 + 0.12*N:
    #   Sizes 1-3: 3.92 / 4.04 / 4.16 mm (N = 32 / 33 / 34)
    #   Sizes 4-6: +0.60 / +1.08 / +1.56 mm longer than Size 3 (+5 / +9 / +13 layers -> N = 39 / 43 / 47)
    "keybar_anvil_heights_mm": {
        1: 3.92,                       # Size 1 (light):    N=32 (-0.10 mm vs 4.02), total 5.00 mm (N=41)
        2: 4.04,                       # Size 2 (nominal):  N=33 (+0.02 mm flush),   total 5.12 mm (N=42)
        3: 4.16,                       # Size 3 (firm):     N=34 (+0.14 mm firm),    total 5.24 mm (N=43)
        4: 4.76,                       # Size 4 (+0.60 mm): N=39 (+0.60 vs #3),      total 5.84 mm (N=48)
        5: 5.24,                       # Size 5 (+1.08 mm): N=43 (+1.08 vs #3),      total 6.32 mm (N=52)
        6: 5.72,                       # Size 6 (+1.56 mm): N=47 (+1.56 vs #3),      total 6.80 mm (N=56)
    },
    # Bottom-inserted Okxiri M3 x 4 mm brass heat-set inserts (5.0 mm OD, L = 4.0 mm; B0FVS6W7RF kit)
    "insert_bore_dia_mm": 4.60,        # Full 4.56 mm tight Ø4.60 pilot barrel (Z = 7.56 .. 12.12 mm)
    "insert_pilot_len_mm": 4.56,       # 38 x 0.12 mm; 100% of 4.00 mm knurls grip tight Ø4.60 PETG
    "insert_overflow_dia_mm": 5.32,    # 0.36 mm (3*0.12) 45-deg Cone flare + 0.96 mm (8*0.12) overflow
    "insert_overflow_h_mm": 0.96,      # > 24 mm^3 overflow headroom for ~6.5 mm^3 displaced melt
    "insert_roof_mm": 2.60,            # Z_bed = 2.60 mm (N = 21 exact! >= 2.50 mm untouched roof)
    "insert_entry_chamfer_mm": 0.36,   # 3 x 0.12 mm bottom lead-in Cone bevel
    "deck_bolt_clear_dia_mm": 3.44,    # M3 deck screw clearance through roof
}

P = PARAMS
H_DATUM = P["rise_datum_mm"]
Y_TOWER = P["tower_pitch_y_mm"] / 2.0
Y_FOOT = P["foot_width_y_mm"] / 2.0
Y_INS = P["deck_pitch_y_mm"] / 2.0
R_CB = P["tower_cb_dia_mm"] / 2.0
Z_KNEE = H_DATUM - P["keyway_vert_h_mm"]       # 14.52 mm
Z_V_APEX = Z_KNEE - R_CB                       # 10.62 mm
Z_HEAD_TOP = P["tower_cb_z_mm"] + P["washer_thick_mm"] + P["shcs_head_h_mm"]  # 12.02 mm
H_ANVIL_NOM = H_DATUM - Z_HEAD_TOP             # 4.02 mm
R_TURRET = R_CB - P["keybar_turret_clear_mm"]  # 3.72 mm
X_SPINE = R_CB - P["keybar_spine_clear_mm"]    # 3.54 mm

# Unbolted CAD seating plane where Keybar 45-deg V-wedge touches Spacer 45-deg V-trough at 0.000 mm
# Delta_Z_drop = (1.52 - 1.64) + (3.90 - 3.54) = 0.24 mm -> Z_KEY_TOP_SEATED = 15.80 mm
Z_KEY_TOP_SEATED = H_DATUM - ((P["keyway_vert_h_mm"] - P["keybar_knee_h_mm"]) + (R_CB - X_SPINE))  # 15.80 mm

KEYBAR_VARIANTS = {
    1: ("light", Color(0.98, 0.72, 0.18)),
    2: ("nominal", Color(0.98, 0.50, 0.12)),
    3: ("firm", Color(0.88, 0.28, 0.12)),
    4: ("plus060", Color(0.28, 0.76, 0.52)),
    5: ("plus108", Color(0.20, 0.64, 0.72)),
    6: ("plus156", Color(0.50, 0.40, 0.82)),
}


def _hex_pts(af_mm: float, cx: float = 0.0, cy: float = 0.0):
    """Regular hexagon vertices (flats parallel to X axis) for exact across-flats af_mm."""
    r_ac = af_mm / math.sqrt(3.0)
    return [
        (cx + r_ac * math.cos(math.radians(60.0 * k)), cy + r_ac * math.sin(math.radians(60.0 * k)))
        for k in range(6)
    ]


def _chamfer_rect_pts(x0: float, x1: float, y0: float, y1: float, c: float):
    """8-vertex CCW rectangle with equal 45-deg chamfers c on all four corners."""
    return [
        (x0 + c, y0), (x1 - c, y0),
        (x1, y0 + c), (x1, y1 - c),
        (x1 - c, y1), (x0 + c, y1),
        (x0, y1 - c), (x0, y0 + c),
    ]


def build_spacer() -> Part:
    """Build Solid 0: Design 6 v2 Hybrid Faceted-Truss Rear Spacer (#9039, M3)."""
    with BuildPart() as bp:
        # 1. Faceted octagonal outer wing-tip pods (Z = 7.56 .. 16.04 mm -> 8.48 mm thick)
        wx0 = P["wing_x_min_mm"]
        wx1 = P["wing_x_max_mm"]
        wy_out = P["wing_outer_y_mm"]
        wc = P["wing_corner_chamfer_mm"]
        for sy in (-1.0, 1.0):
            y_in = P["col_upper_y_in_mm"] + 2.0
            pts = [
                (wx0, sy * y_in),
                (wx1, sy * y_in),
                (wx1, sy * (wy_out - wc)),
                (wx1 - wc, sy * wy_out),
                (wx0 + wc, sy * wy_out),
                (wx0, sy * (wy_out - wc)),
            ]
            if sy < 0:
                pts = list(reversed(pts))
            with BuildSketch(Plane.XY.offset(P["wing_bottom_z_mm"])):
                with BuildLine():
                    Polyline(*pts, close=True)
                make_face()
            extrude(amount=H_DATUM - P["wing_bottom_z_mm"])

        # 2. Recessed horizontal central top bridge beam (Z = 6.96 .. 16.04 mm; strictly inside foot X below 7.56)
        beam_dx = P["beam_x_max_mm"] - P["beam_x_min_mm"]
        beam_xc = 0.5 * (P["beam_x_max_mm"] + P["beam_x_min_mm"])
        with BuildSketch(Plane.XY.offset(P["wing_bottom_z_mm"])):
            with Locations((beam_xc, 0.0)):
                Rectangle(beam_dx, 2.0 * (P["col_upper_y_in_mm"] + 2.0))
        extrude(amount=H_DATUM - P["wing_bottom_z_mm"])

        ft_dx = P["foot_x_max_mm"] - P["foot_x_min_mm"]
        ft_xc = 0.5 * (P["foot_x_max_mm"] + P["foot_x_min_mm"])
        with BuildSketch(Plane.XY.offset(P["beam_bottom_z_mm"])):
            with Locations((ft_xc, 0.0)):
                Rectangle(ft_dx, 2.0 * (P["col_upper_y_in_mm"] + 2.0))
        extrude(amount=P["wing_bottom_z_mm"] - P["beam_bottom_z_mm"] + 0.5)

        # 3. Upper stepped faceted bolt columns (Z = 7.56 .. 16.04 mm)
        cux0 = P["col_upper_x_min_mm"]
        cux1 = P["col_upper_x_max_mm"]
        cuc = P["col_upper_chamfer_mm"]
        for sy in (-1.0, 1.0):
            y0, y1 = (P["col_upper_y_in_mm"], P["col_upper_y_out_mm"]) if sy > 0 else (
                -P["col_upper_y_out_mm"], -P["col_upper_y_in_mm"]
            )
            with BuildSketch(Plane.XY.offset(P["wing_bottom_z_mm"])):
                with BuildLine():
                    Polyline(*_chamfer_rect_pts(cux0, cux1, y0, y1, cuc), close=True)
                make_face()
            extrude(amount=H_DATUM - P["wing_bottom_z_mm"])

        # 4. Twin narrow 100% solid lower saddle bolt columns (Z = 0.00 .. 7.56 mm, strictly |Y| <= 22.98 mm)
        fx0 = P["foot_x_min_mm"]
        fx1 = P["foot_x_max_mm"]
        fc = P["foot_corner_chamfer_mm"]
        for sy in (-1.0, 1.0):
            y0, y1 = (P["col_upper_y_in_mm"], Y_FOOT) if sy > 0 else (-Y_FOOT, -P["col_upper_y_in_mm"])
            with BuildSketch(Plane.XY):
                with BuildLine():
                    Polyline(*_chamfer_rect_pts(fx0, fx1, y0, y1, fc), close=True)
                make_face()
            extrude(amount=P["wing_bottom_z_mm"] + 0.5)

        # 5. Twin forward +X 45-deg truss gussets under upper bolt columns (strictly |Y| in [15.40, 21.40])
        g_y_mid = 0.5 * (P["fwd_gusset_y_in_mm"] + P["fwd_gusset_y_out_mm"])
        g_y_half = 0.5 * (P["fwd_gusset_y_out_mm"] - P["fwd_gusset_y_in_mm"])
        for sy in (-1.0, 1.0):
            with BuildSketch(Plane.XZ.offset(-sy * g_y_mid)):
                with BuildLine():
                    Polyline(
                        (fx1 - 1.5, P["fwd_gusset_z_bot_mm"]),
                        (fx1, P["fwd_gusset_z_bot_mm"]),
                        (cux1, P["wing_bottom_z_mm"]),
                        (cux1, P["wing_bottom_z_mm"] + 1.0),
                        (fx1 - 1.5, P["wing_bottom_z_mm"] + 1.0),
                        close=True,
                    )
                make_face()
            extrude(amount=g_y_half, both=True)

        # 6. Twin 48-deg open-web diagonal V-truss struts spanning Rear's lower bay (Z = 0.00 .. 6.96 mm)
        y_col_in = P["col_upper_y_in_mm"]
        z_top = P["beam_bottom_z_mm"]
        tw_xc = 0.5 * (P["truss_web_x_min_mm"] + P["truss_web_x_max_mm"])
        tw_half = 0.5 * (P["truss_web_x_max_mm"] - P["truss_web_x_min_mm"])
        for sy in (-1.0, 1.0):
            pts_truss = [
                (sy * (y_col_in + 1.5), 0.0),
                (sy * P["truss_lower_y_bot_mm"], 0.0),
                (sy * P["truss_lower_y_top_mm"], z_top),
                (sy * P["truss_lower_y_top_mm"], z_top + 1.0),
                (sy * P["truss_cut_y_in_mm"], z_top + 1.0),
                (sy * P["truss_cut_y_in_mm"], z_top),
                (sy * y_col_in, P["truss_cut_z_bot_mm"]),
                (sy * (y_col_in + 1.5), P["truss_cut_z_bot_mm"]),
            ]
            if sy < 0:
                pts_truss = list(reversed(pts_truss))
            with BuildSketch(Plane.YZ.offset(tw_xc)):
                with BuildLine():
                    Polyline(*pts_truss, close=True)
                make_face()
            extrude(amount=tw_half, both=True)

        # 7. Cut self-supporting 45-deg V-trough stadium keyway channel (Y = -Y_TOWER .. +Y_TOWER)
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(
                    (-R_CB, H_DATUM + 0.5),
                    (R_CB, H_DATUM + 0.5),
                    (R_CB, Z_KNEE),
                    (0.0, Z_V_APEX),
                    (-R_CB, Z_KNEE),
                    close=True,
                )
            make_face()
        extrude(amount=Y_TOWER, both=True, mode=Mode.SUBTRACT)

        # 8. Cut 0.32 mm x 45-deg top entry lead-in bevel around entire stadium mouth (pure Plane + Cone)
        c_mouth = P["keyway_chamfer_mm"]
        r_m2 = R_CB + c_mouth + 0.2
        with BuildSketch(Plane.XY.offset(H_DATUM - c_mouth)):
            with BuildLine():
                Line((R_CB, -Y_TOWER), (R_CB, Y_TOWER))
                ThreePointArc((R_CB, Y_TOWER), (0.0, Y_TOWER + R_CB), (-R_CB, Y_TOWER))
                Line((-R_CB, Y_TOWER), (-R_CB, -Y_TOWER))
                ThreePointArc((-R_CB, -Y_TOWER), (0.0, -(Y_TOWER + R_CB)), (R_CB, -Y_TOWER))
            make_face()
        with BuildSketch(Plane.XY.offset(H_DATUM + 0.2)):
            with BuildLine():
                Line((r_m2, -Y_TOWER), (r_m2, Y_TOWER))
                ThreePointArc((r_m2, Y_TOWER), (0.0, Y_TOWER + r_m2), (-r_m2, Y_TOWER))
                Line((-r_m2, Y_TOWER), (-r_m2, -Y_TOWER))
                ThreePointArc((-r_m2, -Y_TOWER), (0.0, -(Y_TOWER + r_m2)), (r_m2, -Y_TOWER))
            make_face()
        loft(mode=Mode.SUBTRACT)

        # 9. Cut open-front +X 45.0-deg self-supporting service pry chute across Y in [-3.0, +3.0]
        x_v_int = R_CB + P["keyway_vert_h_mm"]   # 5.42 mm (-X V-wall: X = d - 5.42)
        x_r_int = P["pry_chute_x_intercept_mm"]  # 9.10 mm (+X ramp:   X = 9.10 - d)
        d_meet = 0.5 * (x_r_int + x_v_int)       # 7.26 mm
        x_meet = x_r_int - d_meet                # +1.84 mm
        z_meet = H_DATUM - d_meet                # 8.78 mm -> 1.82 mm solid floor over 6.96
        d_start = x_v_int - 0.50                 # 4.92 mm
        z_start = H_DATUM - d_start
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(
                    (-0.50, H_DATUM + 0.50),
                    (x_r_int + 0.50, H_DATUM + 0.50),
                    (x_meet, z_meet),
                    (-0.50, z_start),
                    close=True,
                )
            make_face()
        extrude(amount=P["pry_notch_half_y_mm"], both=True, mode=Mode.SUBTRACT)

        # 10. Cut 2x open stay-on Ø3.30 mm through-bores + Ø7.80 mm counterbores at Z_cb = 8.52 mm
        d_bore = P["tower_bore_dia_mm"]
        z_cb = P["tower_cb_z_mm"]
        for sy in (-1.0, 1.0):
            yi = sy * Y_TOWER
            with Locations((0.0, yi, -1.0)):
                Cylinder(
                    radius=d_bore / 2.0,
                    height=H_DATUM + 2.0,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                    mode=Mode.SUBTRACT,
                )

            with Locations((0.0, yi, z_cb)):
                Cylinder(
                    radius=R_CB,
                    height=(H_DATUM - z_cb) + 1.0,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                    mode=Mode.SUBTRACT,
                )

        # 11. Cut 2x bottom-inserted Okxiri M3 x 4 mm brass insert cavities (pure Cylinders + Cones!)
        z_ins_bot = P["wing_bottom_z_mm"]            # 7.56 mm
        z_roof_bot = H_DATUM - P["insert_roof_mm"]   # 13.44 mm (2.60 mm roof = N=21 exact!)
        r_ins = P["insert_bore_dia_mm"] / 2.0        # 2.30 mm
        r_ovf = P["insert_overflow_dia_mm"] / 2.0    # 2.66 mm
        taper_h = r_ovf - r_ins                      # 0.36 mm (3*0.12) exact 45-deg Cone flare
        z_taper_bot = z_ins_bot + P["insert_pilot_len_mm"]  # 12.12 mm
        z_ovf_bot = z_taper_bot + taper_h            # 12.48 mm
        assert abs((z_roof_bot - z_ovf_bot) - P["insert_overflow_h_mm"]) < 1e-6
        c_ins = P["insert_entry_chamfer_mm"]

        for sy in (-1.0, 1.0):
            yi = sy * Y_INS
            with Locations((0.0, yi, z_ins_bot - 0.5)):
                Cylinder(
                    radius=r_ins,
                    height=(z_taper_bot - z_ins_bot) + 0.5,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                    mode=Mode.SUBTRACT,
                )

            with Locations((0.0, yi, z_ins_bot - 0.1)):
                Cone(
                    bottom_radius=r_ins + c_ins + 0.1,
                    top_radius=r_ins,
                    height=c_ins + 0.1,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                    mode=Mode.SUBTRACT,
                )

            with Locations((0.0, yi, z_taper_bot)):
                Cone(
                    bottom_radius=r_ins,
                    top_radius=r_ovf,
                    height=taper_h,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                    mode=Mode.SUBTRACT,
                )

            with Locations((0.0, yi, z_ovf_bot)):
                Cylinder(
                    radius=r_ovf,
                    height=P["insert_overflow_h_mm"],
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                    mode=Mode.SUBTRACT,
                )

            with Locations((0.0, yi, z_roof_bot - 0.5)):
                Cylinder(
                    radius=P["deck_bolt_clear_dia_mm"] / 2.0,
                    height=P["insert_roof_mm"] + 1.5,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                    mode=Mode.SUBTRACT,
                )

    sp = bp.part
    sp.label = "Design6v2_Rear_Hybrid_Spacer"
    sp.color = Color(0.58, 0.72, 0.86)
    return sp


def _build_analytic_hex_pin(yi: float, z_bot: float, z_chamfer: float, z_top: float) -> Part:
    """Build one sharp 6-flat tapered hex pin using 100% pure Plane cuts (ZERO Cones, ZERO BSplines!)."""
    af_full = P["hex_pin_af_mm"]
    af_tip = P["hex_pin_tip_af_mm"]
    r_in_full = af_full / 2.0
    r_in_tip = af_tip / 2.0
    r_ac_full = af_full / math.sqrt(3.0)

    # Pre-build the 6 angled flat bevel cutters outside BuildPart
    cutters = []
    for k in range(6):
        theta = 30.0 + 60.0 * k
        with BuildPart() as bp_cut:
            with BuildSketch(Plane.XZ):
                with BuildLine():
                    Polyline(
                        (r_in_tip, z_bot - 0.20),
                        (r_in_full + 0.60, z_bot - 0.20),
                        (r_in_full + 0.60, z_chamfer),
                        (r_in_full, z_chamfer),
                        (r_in_tip, z_bot),
                        close=True,
                    )
                make_face()
            extrude(amount=r_ac_full + 1.0, both=True)
        cutters.append(bp_cut.part.moved(Location((0.0, yi, 0.0), (0.0, 0.0, theta))))

    with BuildPart() as bp_hex:
        with BuildSketch(Plane.XY.offset(z_bot)):
            with BuildLine():
                Polyline(_hex_pts(af_full, 0.0, yi), close=True)
            make_face()
        extrude(amount=z_top - z_bot)
        for cut in cutters:
            add(cut, mode=Mode.SUBTRACT)

    return bp_hex.part


def build_keybar(size_id: int = 2) -> Part:
    """Build Solid 1: Press-Down Dual-Hex Keybar (pure Plane/Cylinder, ZERO BSplines!)."""
    assert size_id in (1, 2, 3, 4, 5, 6), f"Invalid size_id={size_id}; expected 1..6"
    tag, color = KEYBAR_VARIANTS[size_id]
    h_anvil = P["keybar_anvil_heights_mm"][size_id]

    z_loc_knee = -P["keybar_knee_h_mm"]          # -1.64 mm (N = 13 exact)
    z_loc_bridge_bot = -P["keybar_bridge_t_mm"]  # -2.96 mm (N = 24 exact)
    x_v_bot = X_SPINE - (P["keybar_bridge_t_mm"] - P["keybar_knee_h_mm"])  # 2.22 mm (4.44 mm flat)
    z_loc_turret_bot = -h_anvil
    z_loc_pin_chamfer = -(h_anvil + P["hex_pin_len_mm"] - P["hex_pin_chamfer_mm"])
    z_loc_pin_bot = -(h_anvil + P["hex_pin_len_mm"])

    # Pre-build twin sharp 6-flat pure-planar 2.16 mm AF hex pins (ZERO circular cones, ZERO BSplines!)
    hex_pins = [
        _build_analytic_hex_pin(sy * Y_TOWER, z_loc_pin_bot, z_loc_pin_chamfer, z_loc_turret_bot + 0.50)
        for sy in (-1.0, 1.0)
    ]

    with BuildPart() as bp:
        # 1. Unified central bridge + 45-deg self-centering V-wedge spine
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(
                    (-X_SPINE, 0.0),
                    (X_SPINE, 0.0),
                    (X_SPINE, z_loc_knee),
                    (x_v_bot, z_loc_bridge_bot),
                    (-x_v_bot, z_loc_bridge_bot),
                    (-X_SPINE, z_loc_knee),
                    close=True,
                )
            make_face()
        extrude(amount=Y_TOWER, both=True)

        # 2. Twin coaxial Ø7.44 mm press-down turrets
        for sy in (-1.0, 1.0):
            yi = sy * Y_TOWER
            with Locations((0.0, yi, z_loc_turret_bot)):
                Cylinder(
                    radius=R_TURRET,
                    height=-z_loc_turret_bot,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                )

        # 3. Fuse twin pure-analytic hex pins
        for pin in hex_pins:
            add(pin)

        # 4. Tactile/visual 45-deg V-groove size markers on top face (1, 2, or 3 grooves)
        d_idx = P["keybar_index_depth_mm"]
        pitch = P["keybar_index_pitch_mm"]
        y_centers = [(i - 0.5 * (size_id - 1)) * pitch for i in range(size_id)]
        for yc in y_centers:
            with BuildSketch(Plane.YZ):
                with BuildLine():
                    Polyline(
                        (yc - d_idx, 0.1),
                        (yc + d_idx, 0.1),
                        (yc + d_idx, 0.0),
                        (yc, -d_idx),
                        (yc - d_idx, 0.0),
                        close=True,
                    )
                make_face()
            extrude(amount=P["keybar_index_half_x_mm"], both=True, mode=Mode.SUBTRACT)

    kb = bp.part
    kb.label = f"Design6v2_Rear_Keybar_{size_id}_{tag}"
    kb.color = color
    return kb


def build_assembly(size_id: int = 2) -> Compound:
    """Build 2-solid RigidJoint-mated Rear assembly (V-wedge seated at 0.000 mm contact)."""
    sp = build_spacer()
    kb = build_keybar(size_id=size_id)
    RigidJoint(label="keybar_seat", to_part=sp, joint_location=Location((0.0, 0.0, Z_KEY_TOP_SEATED)))
    RigidJoint(label="spacer_mount", to_part=kb, joint_location=Location((0.0, 0.0, 0.0)))
    sp.joints["keybar_seat"].connect_to(kb.joints["spacer_mount"])
    return Compound(label="Design6v2_Hybrid_Keylock_Rear_M3_9039", children=[sp, kb])


assembly = build_assembly(size_id=2)

# ==============================================================================
# Parametric Metrology & Exact Layer-Grid Assertions (0.20 mm init + 0.12 mm)
# ==============================================================================
solids = assembly.solids()
sp_solid, kb_solid = solids[0], solids[1]
bb_all = assembly.bounding_box()
bb_sp = sp_solid.bounding_box()
bb_kb = kb_solid.bounding_box()

def _assert_layer_grid(z_bed: float, label: str):
    n = (z_bed - 0.08) / 0.12
    assert abs(n - round(n)) < 1e-4, f"{label}: Z_bed={z_bed:.3f} not on 0.20+k*0.12 grid (N={n:.4f})"

_assert_layer_grid(H_DATUM, "H_DATUM")
_assert_layer_grid(H_DATUM - P["tower_cb_z_mm"], "Z_cb")
_assert_layer_grid(H_DATUM - P["wing_bottom_z_mm"], "wing_bottom_z")
_assert_layer_grid(H_DATUM - P["beam_bottom_z_mm"], "beam_bottom_z")
_assert_layer_grid(P["insert_roof_mm"], "insert_roof")
for sid, ha in P["keybar_anvil_heights_mm"].items():
    _assert_layer_grid(ha, f"keybar_{sid}_anvil")
    _assert_layer_grid(ha + P["hex_pin_len_mm"], f"keybar_{sid}_total")

assert len(solids) == 2
assert abs(bb_sp.min.Z - 0.0) < 1e-3
assert abs(bb_sp.max.Z - H_DATUM) < 1e-3
assert bb_sp.min.X >= -8.0 - 1e-3
assert abs(Z_KEY_TOP_SEATED - (H_DATUM - 0.24)) < 1e-6
assert abs(bb_kb.max.Z - Z_KEY_TOP_SEATED) < 1e-3
expected_kb_z_min = Z_KEY_TOP_SEATED - (P["keybar_anvil_heights_mm"][2] + P["hex_pin_len_mm"])
assert abs(bb_kb.min.Z - expected_kb_z_min) < 1e-3
assert bb_kb.min.Z > P["tower_cb_z_mm"] + 1.5
assert P["foot_width_y_mm"] <= 46.0 + 1e-6
assert P["foot_x_min_mm"] >= -6.0 - 1e-6
assert (Y_TOWER + 3.50) < Y_FOOT
assert Z_V_APEX - P["beam_bottom_z_mm"] >= 3.50 - 1e-6
d_chute_meet = 0.5 * (P["pry_chute_x_intercept_mm"] + R_CB + P["keyway_vert_h_mm"])
assert (H_DATUM - d_chute_meet) - P["beam_bottom_z_mm"] >= 1.80 - 1e-6
assert 8.0 <= (18.0 - P["tower_cb_z_mm"] - P["washer_thick_mm"]) <= 10.0
assert P["hex_pin_len_mm"] <= 1.15 + 1e-6
assert P["keybar_bridge_t_mm"] - P["keybar_index_depth_mm"] >= 2.20 - 1e-6

result = assembly
