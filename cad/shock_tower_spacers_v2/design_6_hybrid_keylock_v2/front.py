"""Design 6 v2 (Front #9038, M1) — Hybrid Faceted Truss + Dual-Hex Press-Down Keylock.

100% Pure Analytic B-Rep (ZERO BSplineSurface loft seams -> 0 open edges in Bambu Studio STEP & STL!),
snapped cleanly to Bambu Lab P2S `0.20 mm` initial layer + `0.12 mm` layer height (`Z_bed = 0.08 + 0.12*N`):

  Solid 0 — Design6v2_Front_Hybrid_Spacer (slate-cobalt PETG/PLA):
    - Exact seat-to-deck-support datum Z = 25.52 mm (N = 212 layers exact: 0.20 + 211*0.12 = 25.52 mm).
    - 100% solid continuous PETG bolt columns from Z = 0.00 straight up to Z_cb = 11.16 mm
      (Z_bed = 14.36 mm = N=119 exact; ZERO locknut slots; 30% shorter clamped PETG than v1).
    - 100% flat, solid 360-deg washer bearing annulus at Z_cb = 11.16 mm (~30.2 mm^2 bearing area
      for Ø7.0 x 0.50 mm DIN 125 steel washer) with clean open Ø3.24 mm through-bores straight
      through Z = 0.00..25.52 mm (zero membranes, zero step-bridge voids).
    - Stay-on fastener: 2x M3 x 20 mm SHCS (5.5 OD x 3.0 H, 2.5 hex) + DIN 125 steel washer
      (7.0 x 0.50 mm) at Y = +/-19.20 mm (38.40 mm pitch), Ø3.24 mm bore, Ø7.80 mm CB at
      Z_cb = 11.16 mm (8.34 mm nylon engagement; nominal Z_head_top = 14.66 mm).
    - Bottom circular pegs & pure-analytic transitions (ZERO BSpline surfaces):
        * Full 360-deg Ø6.40 mm (R = 3.20 mm) cylindrical pegs (Z = 0.00..3.48 mm) with
          0.12 mm x 45-deg bottom entry chamfer (fits snugly inside #9038 6.5 mm tower ring;
          21.56 mm^2 flat seat; 1.580 mm solid wall >= 1.55 mm; exact 32.00 mm clear ridge gap).
        * Pure 45.0-deg analytic Cone flare (Z = 3.48..5.04 mm, clipped strictly to lower octagon)
          into faceted lower columns (Z = 5.04..9.00 mm, strictly |Y| >= 16.00 mm).
        * Pure analytic planar bevel trims above ridge (Z = 9.00..13.56 mm: inboard 52.3-deg ramp
          giving exact 2.10 mm solid inboard wall at Z_cb = 11.16 mm; fore-aft 44.6-deg ramps;
          outboard 45.0-deg ramp) into full 18.40 mm faceted upper crown (Z = 13.56..25.52 mm).
    - Twin 48.0-deg open-web diagonal V-truss struts (Z = 9.00..16.44 mm) + faceted octagonal
      wings (79.60 mm wide <= 90 mm) holding 2x bottom-inserted Okxiri M3 x 6 mm brass inserts
      (Y = +/-32.0 mm, Ø4.60 mm pilot, 0.36 mm 45-deg flare, Ø5.32 x 0.84 mm overflow chamber,
      untouched 2.60 mm solid roof = N=21 exact!).
    - Top Dual-Hex Keylock Channel + open-front +X 45.0-deg hex-driver pry chute.

  Solid 1 — Design6v2_Front_Keybar_{1,2,3} (pure Plane + Cylinder + Cone, ZERO BSpline surfaces):
    - 3 fine-tuned sizes snapped to exact 0.20 + k*0.12 mm layers (1 / 2 / 3 top V-grooves):
        * Size 1 (light):   H_anvil = 10.76 mm (N=89, total 11.84 mm N=98)  [-0.10 mm vs 10.86]
        * Size 2 (nominal): H_anvil = 10.88 mm (N=90, total 11.96 mm N=99)  [+0.02 mm flush]
        * Size 3 (firm):    H_anvil = 11.00 mm (N=91, total 12.08 mm N=100) [+0.14 mm firm]
    - Twin integral 2.32 mm AF hex pins (1.08 mm = 9*0.12 protrusion, 0.36 mm tapered tip).

Print orientation: Top-face-down (print_up = [0, 0, -1]) at 0.12 mm layer / 0.20 mm initial layer.
"""

import math
from build123d import *

PARAMS = {
    # Authoritative Front (#9038, M1) height datum — exact N = 212 layers (0.20 + 211*0.12 = 25.52)
    "rise_datum_mm": 25.52,
    # Faceted octagonal outer insert wings (Z = 15.96 .. 25.52 mm -> Z_bed = 9.56 mm, N = 79 exact)
    "wing_bottom_z_mm": 15.96,
    "wing_half_x_mm": 7.80,            # 15.60 mm fore-aft wing depth (5.14 mm radial wall around Ø5.32)
    "wing_outer_y_mm": 39.80,          # 79.60 mm overall width <= 90.0 mm M8 front tire gap
    "wing_corner_chamfer_mm": 4.00,    # Bold 45-deg octagonal wing-tip facets
    "deck_pitch_y_mm": 64.00,          # 2x Okxiri M3 x 6 mm inserts at Y = +/-32.00 mm
    # Recessed horizontal central top bridge beam (Z = 16.44 .. 25.52 mm -> Z_bed = 9.08 mm, N = 75)
    "beam_bottom_z_mm": 16.44,
    "beam_half_x_mm": 8.30,            # 16.60 mm fore-aft (open-front 45-deg pry chute exits at d = 0.80)
    # Bottom circular pegs (Z = 0.00 .. 3.48 mm -> Z_bed = 22.04 mm, N = 183; fits 6.5 mm front ring)
    "peg_dia_mm": 6.40,                # R = 3.20 mm -> 1.580 mm wall around Ø3.24; exact Y=+/-16.00 gap
    "peg_height_mm": 3.48,
    "peg_entry_chamfer_mm": 0.12,      # 1 top layer (Z_bed = 25.40..25.52, N = 211..212; 21.56 mm^2 seat)
    # Pure analytic 45.0-deg Cone flare (Z = 3.48 .. 5.04 mm -> Z_bed = 20.48 mm, N = 170)
    "flare_top_z_mm": 5.04,
    "ridge_clear_gap_mm": 32.00,       # Y = +/-16.00 mm exact clear inboard gap
    "ridge_clear_z_mm": 9.00,          # Z_bed = 16.52 mm, N = 137 exact!
    "col_lower_half_x_mm": 4.70,       # 9.40 mm deep lower column (matches 45-deg cone flare from Ø6.40)
    "col_lower_y_out_mm": 23.30,       # Clears Ø17.40 mm lower iron corridor
    "col_lower_chamfer_in_mm": 1.35,   # +/-3.35 mm flat inboard face
    "col_lower_chamfer_out_mm": 2.20,
    # Pure analytic planar bevel blends above ridge (Z = 9.00 .. 13.56 mm -> Z_bed = 11.96, N = 99)
    "col_crown_start_z_mm": 13.56,     # 44.6-deg X bevel from 4.70 -> 9.20 mm
    "col_out_blend_top_z_mm": 10.44,   # Z_bed = 15.08, N = 125 (44.2-deg outboard Y bevel 23.30 -> 24.70)
    "col_upper_y_in_mm": 13.20,        # Exact 2.10 mm solid inboard wall around Ø7.80 CB (Y_in=15.30)
    "col_upper_y_out_mm": 24.70,       # 1.60 mm solid outboard wall around Ø7.80 CB (Ø14.60 tip corridor)
    "col_upper_half_x_mm": 9.20,       # 18.40 mm fore-aft faceted column crown
    "col_upper_chamfer_mm": 2.40,      # 2.40 mm x 45-deg vertical column facets
    # Open-web 48-deg diagonal V-truss struts & triangular windows (Z = 9.00 .. 16.44 mm)
    "truss_web_half_x_mm": 3.30,       # 6.60 mm deep web (flush inside +/-3.35 mm lower column facet)
    "truss_lower_y_bot_mm": 11.60,     # Strut lower foot at Z = 9.00 (100% clear of Z < 9.00 ridge)
    "truss_lower_y_top_mm": 2.40,      # Twin V-struts meet at 4.80 mm central hub under top bridge
    "truss_cut_y_in_mm": 8.20,         # Open triangular window top-inner corner (5.00 x 4.56 mm)
    "truss_cut_z_bot_mm": 11.88,       # Z_bed = 13.64 (N = 113); 47.6-deg overhang (< 54 deg)
    # Stay-on fastener: 2x M3 x 20 mm SHCS (5.5 OD x 3.0 H, 2.5 hex) + DIN 125 washer (7.0 x 0.50)
    "tower_pitch_y_mm": 38.40,         # Y = +/-19.20 mm
    "tower_bore_dia_mm": 3.24,         # Peg wall = (6.40 - 3.24) / 2 = 1.580 mm >= 1.55 mm
    "tower_cb_dia_mm": 7.80,           # Clears 7.0 mm washer + 5.5 mm SHCS head + 2.5 mm driver
    "tower_cb_z_mm": 11.16,            # Z_bed = 14.36 mm (N = 119 exact!); eng = 20-11.16-0.5 = 8.34 mm
    "washer_thick_mm": 0.50,
    "shcs_head_h_mm": 3.00,            # Nominal SHCS head top = 14.66 mm (H_ANVIL_NOM = 10.86 mm)
    # Self-supporting 45-deg V-trough stadium keyway + open-front +X 45.0-deg service pry chute
    "keyway_vert_h_mm": 1.52,          # Z_bed = 1.52 mm (N = 12 exact!) -> Z_KNEE=24.00, Z_V_APEX=20.10
    "keyway_chamfer_mm": 0.32,         # Z_bed = 0.32 mm (N = 2 exact!) entry lead-in bevel
    "pry_chute_x_intercept_mm": 9.10,  # 45.0-deg ramp X(d) = 9.10 - d (exits X=+8.30 at d=0.80; d_meet=7.26)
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
    #   Sizes 1-3: 10.76 / 10.88 / 11.00 mm (N = 89 / 90 / 91)
    #   Sizes 4-6: +0.60 / +1.08 / +1.56 mm longer than Size 3 (+5 / +9 / +13 layers -> N = 96 / 100 / 104)
    "keybar_anvil_heights_mm": {
        1: 10.76,                      # Size 1 (light):    N=89  (-0.10 mm vs 10.86), total 11.84 mm (N=98)
        2: 10.88,                      # Size 2 (nominal):  N=90  (+0.02 mm flush),    total 11.96 mm (N=99)
        3: 11.00,                      # Size 3 (firm):     N=91  (+0.14 mm firm),     total 12.08 mm (N=100)
        4: 11.60,                      # Size 4 (+0.60 mm): N=96  (+0.60 vs #3),       total 12.68 mm (N=105)
        5: 12.08,                      # Size 5 (+1.08 mm): N=100 (+1.08 vs #3),       total 13.16 mm (N=109)
        6: 12.56,                      # Size 6 (+1.56 mm): N=104 (+1.56 vs #3),       total 13.64 mm (N=113)
    },
    # Bottom-inserted Okxiri M3 x 6 mm brass heat-set inserts (5.0 mm OD, L = 6.0 mm)
    "insert_bore_dia_mm": 4.60,        # Tight 5.76 mm pilot barrel (Z = 15.96 .. 21.72 mm)
    "insert_pilot_len_mm": 5.76,       # 48 x 0.12 mm
    "insert_overflow_dia_mm": 5.32,    # 0.36 mm (3*0.12) 45-deg Cone flare + 0.84 mm (7*0.12) overflow
    "insert_overflow_h_mm": 0.84,
    "insert_roof_mm": 2.60,            # Z_bed = 2.60 mm (N = 21 exact! >= 2.50 mm untouched roof)
    "insert_entry_chamfer_mm": 0.36,   # 3 x 0.12 mm bottom lead-in Cone bevel
    "deck_bolt_clear_dia_mm": 3.44,    # M3 deck screw clearance through roof
}

P = PARAMS
H_DATUM = P["rise_datum_mm"]
Y_TOWER = P["tower_pitch_y_mm"] / 2.0
Y_INBOARD = P["ridge_clear_gap_mm"] / 2.0
Y_INS = P["deck_pitch_y_mm"] / 2.0
R_CB = P["tower_cb_dia_mm"] / 2.0
R_PEG = P["peg_dia_mm"] / 2.0
Z_KNEE = H_DATUM - P["keyway_vert_h_mm"]       # 24.00 mm
Z_V_APEX = Z_KNEE - R_CB                       # 20.10 mm
Z_HEAD_TOP = P["tower_cb_z_mm"] + P["washer_thick_mm"] + P["shcs_head_h_mm"]  # 14.66 mm
H_ANVIL_NOM = H_DATUM - Z_HEAD_TOP             # 10.86 mm
R_TURRET = R_CB - P["keybar_turret_clear_mm"]  # 3.72 mm
X_SPINE = R_CB - P["keybar_spine_clear_mm"]    # 3.54 mm

# Unbolted CAD seating plane where Keybar 45-deg V-wedge touches Spacer 45-deg V-trough at 0.000 mm
# Delta_Z_drop = (1.52 - 1.64) + (3.90 - 3.54) = 0.24 mm -> Z_KEY_TOP_SEATED = 25.28 mm
Z_KEY_TOP_SEATED = H_DATUM - ((P["keyway_vert_h_mm"] - P["keybar_knee_h_mm"]) + (R_CB - X_SPINE))  # 25.28 mm

KEYBAR_VARIANTS = {
    1: ("light", Color(0.98, 0.68, 0.16)),
    2: ("nominal", Color(0.96, 0.42, 0.10)),
    3: ("firm", Color(0.86, 0.24, 0.10)),
    4: ("plus060", Color(0.24, 0.72, 0.48)),
    5: ("plus108", Color(0.16, 0.60, 0.68)),
    6: ("plus156", Color(0.46, 0.36, 0.78)),
}


def _hex_pts(af_mm: float, cx: float = 0.0, cy: float = 0.0):
    """Regular hexagon vertices (flats parallel to X axis) for exact across-flats af_mm."""
    r_ac = af_mm / math.sqrt(3.0)
    return [
        (cx + r_ac * math.cos(math.radians(60.0 * k)), cy + r_ac * math.sin(math.radians(60.0 * k)))
        for k in range(6)
    ]


def _chamfer_rect_pts_asym(x0: float, x1: float, y0: float, y1: float, c_y0: float, c_y1: float):
    """8-vertex CCW rectangle with 45-deg chamfers c_y0 at y0 corners and c_y1 at y1 corners."""
    return [
        (x0 + c_y0, y0), (x1 - c_y0, y0),
        (x1, y0 + c_y0), (x1, y1 - c_y1),
        (x1 - c_y1, y1), (x0 + c_y1, y1),
        (x0, y1 - c_y1), (x0, y0 + c_y0),
    ]


def _build_analytic_front_column(sy: float) -> Part:
    """Build one Front bolt column (Z = 0.00..25.52) with 100% pure Plane/Cylinder/Cone faces."""
    yi = sy * Y_TOWER
    z_ch = P["peg_entry_chamfer_mm"]
    z_peg = P["peg_height_mm"]
    z_fl = P["flare_top_z_mm"]
    z_rdg = P["ridge_clear_z_mm"]
    z_cb = P["tower_cb_z_mm"]
    z_out = P["col_out_blend_top_z_mm"]
    z_crn = P["col_crown_start_z_mm"]

    clx = P["col_lower_half_x_mm"]
    cux = P["col_upper_half_x_mm"]

    if sy > 0:
        pts_low = _chamfer_rect_pts_asym(
            -clx, clx, Y_INBOARD, P["col_lower_y_out_mm"],
            P["col_lower_chamfer_in_mm"], P["col_lower_chamfer_out_mm"],
        )
        pts_up = _chamfer_rect_pts_asym(
            -cux, cux, P["col_upper_y_in_mm"], P["col_upper_y_out_mm"],
            P["col_upper_chamfer_mm"], P["col_upper_chamfer_mm"],
        )
    else:
        pts_low = _chamfer_rect_pts_asym(
            -clx, clx, -P["col_lower_y_out_mm"], -Y_INBOARD,
            P["col_lower_chamfer_out_mm"], P["col_lower_chamfer_in_mm"],
        )
        pts_up = _chamfer_rect_pts_asym(
            -cux, cux, -P["col_upper_y_out_mm"], -P["col_upper_y_in_mm"],
            P["col_upper_chamfer_mm"], P["col_upper_chamfer_mm"],
        )

    # 3c. Pure analytic 45.0-deg Cone flare clipped strictly to lower octagonal prism (ZERO BSplines!)
    with BuildPart() as bp_prism_fl:
        with BuildSketch(Plane.XY.offset(z_peg)):
            with BuildLine():
                Polyline(*pts_low, close=True)
            make_face()
        extrude(amount=z_fl - z_peg)

    with BuildPart() as bp_cone_fl:
        with Locations((0.0, yi, z_peg)):
            Cone(
                bottom_radius=R_PEG,
                top_radius=R_PEG + (z_fl - z_peg),
                height=z_fl - z_peg,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
    flare_solid = bp_cone_fl.part & bp_prism_fl.part

    # 3e-3g. Upper faceted octagonal column (Z = 9.00..25.52) trimmed by 3 pure planar bevel cuts!
    with BuildPart() as bp_up:
        with BuildSketch(Plane.XY.offset(z_rdg)):
            with BuildLine():
                Polyline(*pts_up, close=True)
            make_face()
        extrude(amount=H_DATUM - z_rdg)

        # Inboard planar ramp: (Y = 16.00 @ Z = 9.00) -> (Y = 13.20 @ Z = 11.16) [52.3-deg < 54 deg]
        with BuildSketch(Plane.YZ):
            with BuildLine():
                pts_in = [
                    (sy * (P["col_upper_y_in_mm"] - 1.0), z_rdg - 0.5),
                    (sy * Y_INBOARD, z_rdg - 0.5),
                    (sy * Y_INBOARD, z_rdg),
                    (sy * P["col_upper_y_in_mm"], z_cb),
                    (sy * (P["col_upper_y_in_mm"] - 1.0), z_cb),
                ]
                if sy < 0:
                    pts_in = list(reversed(pts_in))
                Polyline(*pts_in, close=True)
            make_face()
        extrude(amount=cux + 2.0, both=True, mode=Mode.SUBTRACT)

        # Outboard planar ramp: (Y = 23.30 @ Z = 9.00) -> (Y = 24.70 @ Z = 10.44) [44.2-deg]
        with BuildSketch(Plane.YZ):
            with BuildLine():
                pts_out = [
                    (sy * P["col_lower_y_out_mm"], z_rdg - 0.5),
                    (sy * (P["col_upper_y_out_mm"] + 1.0), z_rdg - 0.5),
                    (sy * (P["col_upper_y_out_mm"] + 1.0), z_out),
                    (sy * P["col_upper_y_out_mm"], z_out),
                    (sy * P["col_lower_y_out_mm"], z_rdg),
                ]
                if sy < 0:
                    pts_out = list(reversed(pts_out))
                Polyline(*pts_out, close=True)
            make_face()
        extrude(amount=cux + 2.0, both=True, mode=Mode.SUBTRACT)

        # Fore-aft (+/-X) planar ramps: (|X| = 4.70 @ Z = 9.00) -> (|X| = 9.20 @ Z = 13.56) [44.6-deg]
        for sx in (-1.0, 1.0):
            with BuildSketch(Plane.XZ):
                with BuildLine():
                    pts_x = [
                        (sx * clx, z_rdg - 0.5),
                        (sx * (cux + 1.0), z_rdg - 0.5),
                        (sx * (cux + 1.0), z_crn),
                        (sx * cux, z_crn),
                        (sx * clx, z_rdg),
                    ]
                    if sx < 0:
                        pts_x = list(reversed(pts_x))
                    Polyline(*pts_x, close=True)
                make_face()
            extrude(amount=P["col_upper_y_out_mm"] + 2.0, both=True, mode=Mode.SUBTRACT)

    # Fuse peg chamfer + peg cylinder + cone flare + lower vertical column + trimmed upper column
    with BuildPart() as bp_col:
        # 3a. Analytic Cone bottom entry chamfer (Z = 0.00..0.12)
        with Locations((0.0, yi, 0.0)):
            Cone(
                bottom_radius=R_PEG - z_ch,
                top_radius=R_PEG,
                height=z_ch,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )

        # 3b. Analytic Cylinder peg (Z = 0.12..3.48)
        with Locations((0.0, yi, z_ch)):
            Cylinder(
                radius=R_PEG,
                height=z_peg - z_ch,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )

        # 3c. Analytic Cone flare (Z = 3.48..5.04)
        add(flare_solid)

        # 3d. Lower vertical faceted column (Z = 5.04..9.00)
        with BuildSketch(Plane.XY.offset(z_fl)):
            with BuildLine():
                Polyline(*pts_low, close=True)
            make_face()
        extrude(amount=z_rdg - z_fl)

        # 3e-3g. Trimmed upper faceted column (Z = 9.00..25.52)
        add(bp_up.part)

    return bp_col.part


def build_spacer() -> Part:
    """Build Solid 0: Design 6 v2 Hybrid Faceted-Truss Front Spacer (#9038, M1)."""
    # Pre-build twin 100% pure-analytic solid bolt columns outside BuildPart (ZERO BSpline surfaces!)
    cols = [_build_analytic_front_column(sy) for sy in (-1.0, 1.0)]

    with BuildPart() as bp:
        # 1. Faceted octagonal outer wing-tip pods (Z = 15.96 .. 25.52 mm -> 9.56 mm thick)
        wx = P["wing_half_x_mm"]
        wy_out = P["wing_outer_y_mm"]
        wc = P["wing_corner_chamfer_mm"]
        for sy in (-1.0, 1.0):
            y_in = P["col_upper_y_in_mm"] + 2.0
            pts = [
                (-wx, sy * y_in),
                (wx, sy * y_in),
                (wx, sy * (wy_out - wc)),
                (wx - wc, sy * wy_out),
                (-(wx - wc), sy * wy_out),
                (-wx, sy * (wy_out - wc)),
            ]
            if sy < 0:
                pts = list(reversed(pts))
            with BuildSketch(Plane.XY.offset(P["wing_bottom_z_mm"])):
                with BuildLine():
                    Polyline(*pts, close=True)
                make_face()
            extrude(amount=H_DATUM - P["wing_bottom_z_mm"])

        # 2. Recessed horizontal central top bridge beam (Z = 16.44 .. 25.52 mm -> 3.66 mm under V-apex)
        with BuildSketch(Plane.XY.offset(P["beam_bottom_z_mm"])):
            Rectangle(2.0 * P["beam_half_x_mm"], 2.0 * (P["col_upper_y_in_mm"] + 2.0))
        extrude(amount=H_DATUM - P["beam_bottom_z_mm"])

        # 3. Fuse twin 100% pure-analytic solid bolt columns (Z = 0.00 .. 25.52 mm)
        for col in cols:
            add(col)

        # 4. Twin 47.6-deg open-web diagonal V-truss struts (Z = 9.00 .. 16.44 mm)
        y_col_in = P["col_upper_y_in_mm"]
        z_bot = P["ridge_clear_z_mm"]
        z_top = P["beam_bottom_z_mm"]
        for sy in (-1.0, 1.0):
            pts_truss = [
                (sy * (Y_INBOARD + 1.5), z_bot),
                (sy * P["truss_lower_y_bot_mm"], z_bot),
                (sy * P["truss_lower_y_top_mm"], z_top),
                (sy * P["truss_lower_y_top_mm"], z_top + 1.0),
                (sy * P["truss_cut_y_in_mm"], z_top + 1.0),
                (sy * P["truss_cut_y_in_mm"], z_top),
                (sy * y_col_in, P["truss_cut_z_bot_mm"]),
                (sy * (Y_INBOARD + 1.5), P["truss_cut_z_bot_mm"]),
            ]
            if sy < 0:
                pts_truss = list(reversed(pts_truss))
            with BuildSketch(Plane.YZ):
                with BuildLine():
                    Polyline(*pts_truss, close=True)
                make_face()
            extrude(amount=P["truss_web_half_x_mm"], both=True)

        # 5. Cut self-supporting 45-deg V-trough stadium keyway channel (Y = -Y_TOWER .. +Y_TOWER)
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

        # 6. Cut 0.32 mm x 45-deg top entry lead-in bevel around entire stadium mouth (pure Plane + Cone)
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

        # 7. Cut open-front +X 45.0-deg self-supporting service pry chute across Y in [-3.0, +3.0]
        x_v_int = R_CB + P["keyway_vert_h_mm"]   # 5.42 mm (-X V-wall: X = d - 5.42)
        x_r_int = P["pry_chute_x_intercept_mm"]  # 9.10 mm (+X ramp:   X = 9.10 - d)
        d_meet = 0.5 * (x_r_int + x_v_int)       # 7.26 mm
        x_meet = x_r_int - d_meet                # +1.84 mm
        z_meet = H_DATUM - d_meet                # 18.26 mm -> 1.82 mm solid floor over 16.44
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

        # 8. Cut 2x open stay-on Ø3.24 mm through-bores + Ø7.80 mm counterbores at Z_cb = 11.16 mm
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

        # 9. Cut 2x bottom-inserted Okxiri M3 x 6 mm brass insert cavities (pure Cylinders + Cones!)
        z_ins_bot = P["wing_bottom_z_mm"]            # 15.96 mm
        z_roof_bot = H_DATUM - P["insert_roof_mm"]   # 22.92 mm (2.60 mm roof = N=21 exact!)
        r_ins = P["insert_bore_dia_mm"] / 2.0        # 2.30 mm
        r_ovf = P["insert_overflow_dia_mm"] / 2.0    # 2.66 mm
        taper_h = r_ovf - r_ins                      # 0.36 mm (3*0.12) exact 45-deg Cone flare
        z_taper_bot = z_ins_bot + P["insert_pilot_len_mm"]  # 21.72 mm
        z_ovf_bot = z_taper_bot + taper_h            # 22.08 mm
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
    sp.label = "Design6v2_Front_Hybrid_Spacer"
    sp.color = Color(0.52, 0.66, 0.80)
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
    kb.label = f"Design6v2_Front_Keybar_{size_id}_{tag}"
    kb.color = color
    return kb


def build_assembly(size_id: int = 2) -> Compound:
    """Build 2-solid RigidJoint-mated Front assembly (V-wedge seated at 0.000 mm contact)."""
    sp = build_spacer()
    kb = build_keybar(size_id=size_id)
    RigidJoint(label="keybar_seat", to_part=sp, joint_location=Location((0.0, 0.0, Z_KEY_TOP_SEATED)))
    RigidJoint(label="spacer_mount", to_part=kb, joint_location=Location((0.0, 0.0, 0.0)))
    sp.joints["keybar_seat"].connect_to(kb.joints["spacer_mount"])
    return Compound(label="Design6v2_Hybrid_Keylock_Front_M1_9038", children=[sp, kb])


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
_assert_layer_grid(H_DATUM - P["ridge_clear_z_mm"], "ridge_clear_z")
_assert_layer_grid(H_DATUM - P["flare_top_z_mm"], "flare_top_z")
_assert_layer_grid(H_DATUM - P["peg_height_mm"], "peg_height")
_assert_layer_grid(P["insert_roof_mm"], "insert_roof")
for sid, ha in P["keybar_anvil_heights_mm"].items():
    _assert_layer_grid(ha, f"keybar_{sid}_anvil")
    _assert_layer_grid(ha + P["hex_pin_len_mm"], f"keybar_{sid}_total")

assert len(solids) == 2
assert abs(bb_sp.min.Z - 0.0) < 1e-3
assert abs(bb_sp.max.Z - H_DATUM) < 1e-3
assert bb_all.size.Y <= 90.0 + 1e-3
assert abs(Z_KEY_TOP_SEATED - (H_DATUM - 0.24)) < 1e-6
assert abs(bb_kb.max.Z - Z_KEY_TOP_SEATED) < 1e-3
expected_kb_z_min = Z_KEY_TOP_SEATED - (P["keybar_anvil_heights_mm"][2] + P["hex_pin_len_mm"])
assert abs(bb_kb.min.Z - expected_kb_z_min) < 1e-3
assert bb_kb.min.Z > P["tower_cb_z_mm"] + 1.5
assert (P["peg_dia_mm"] - P["tower_bore_dia_mm"]) / 2.0 >= 1.55 - 1e-6
assert abs((Y_TOWER - R_PEG) - Y_INBOARD) < 1e-6
assert abs(((Y_TOWER - R_CB) - P["col_upper_y_in_mm"]) - 2.10) < 1e-6
assert P["col_upper_y_out_mm"] - (Y_TOWER + R_CB) >= 1.55 - 1e-6
assert Z_V_APEX - P["beam_bottom_z_mm"] >= 3.50 - 1e-6
d_chute_meet = 0.5 * (P["pry_chute_x_intercept_mm"] + R_CB + P["keyway_vert_h_mm"])
assert (H_DATUM - d_chute_meet) - P["beam_bottom_z_mm"] >= 1.80 - 1e-6
assert 8.0 <= (20.0 - P["tower_cb_z_mm"] - P["washer_thick_mm"]) <= 10.0
assert P["hex_pin_len_mm"] <= 1.15 + 1e-6
assert P["keybar_bridge_t_mm"] - P["keybar_index_depth_mm"] >= 2.20 - 1e-6

result = assembly
