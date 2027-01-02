"""Prototype 4 (Rev 5 — Real-Hardware Test-Fit Polish: Inside-Wall Straps + 50.60x34.00 Rx + Pololu M2 Nylocs) —
Stiffened Symmetric 90 mm Long-Overlap Honeycomb Bottom Rails + Single-Piece Quick-Release
Honeycomb Electronics Shell + Monolithic 1-Piece Fixed 12.0 deg Camera Mount.

Target Platform: Autonomous Pacing Robot (Traxxas Ford Fiesta ST Rally BL-2s #74154-4)
Spacer Interface: design_6_hybrid_keylock_v2 (Rear #9039 M3 at X=0.0, Front #9038 M1 at X=323.0) — 100% UNCHANGED!
Shared Datum: Z = 0.000 mm at Bottom Rail Underside (coplanar with both spacer top faces & Dual-Hex Keybars).
Printer/Material: Bambu Lab P2S (256 x 256 x 256 mm), PETG, 0.20 mm initial layer + 0.12 mm layer height
                  (100% of bed-relative horizontal datums & 2-layer Prusa bridges snapped to exact Z_bed = 0.08 + 0.12*N!), ZERO supports.
Geometry Standard: 100% Pure Analytic B-Rep (Plane, Cylinder, Cone — ZERO BSpline surfaces, ZERO open edges!).
Fastener Policy:
  - ZERO sliding/slotted screw holes anywhere — EVERY mounting hole is a precision round hole!
  - ZERO heat-set brass inserts required in any of the 4 Prototype 4 parts — 100% of body-to-body joints
    (8x splice, 6x quick-release deck, 4x camera mount), all 4 Raspberry Pi 5 standoffs, AND both Pololu #2806
    standoffs clamp PETG in pure compression against captive DIN 985 Nyloc locknuts (B0D817NBYV)!
  - Only the 4 tower bolts thread into the existing bottom-inserted brass inserts inside design_6_hybrid_keylock_v2.

4 Printable Solid Components (All pre-oriented upright flat on Z_min = 0.000 mm for zero-support printing):
  Solid 0 — P4_Rear_Rail            (226.0 x 90.0  x 14.24 mm, N=118)  [X = -7.80 .. +218.20; 100% symmetric!]
  Solid 1 — P4_Front_Rail           (235.0 x 90.0  x 14.24 mm, N=118)  [X = +97.20 .. +332.20; 100% symmetric!]
            -> +37.7% stiffer 14.24 mm deep beams across 121.00 mm nested shear splice (X = 97.2..218.2) w/
               45 deg V-keys (0.15 mm/side PETG slip fit) + 8x precision round horizontal M3x20 SHCS into
               inboard-open 43 deg self-supporting captive 5.70 mm AF DIN 985 M3 Nyloc traps!
               Aligned Battery Strap pass-through portals shifted to Y = -8.5..+2.5 straight beneath inside-wall slots!
  Solid 2 — P4_Honeycomb_Deck       (233.0 x 140.0 x 16.04 mm, N=133)  [X = +11.00 .. +244.00; 90.0 mm for X >= 239.5]
            -> +41.3% stiffer 4.04 mm hex-isogrid shell bolting via 6x symmetric (Y=+/-40.0) top-access M3x18
               SHCS into underside captive M3 Nyloc traps in BOTH Rear & Front rails:
               * +Y side: User-owned 144.32 x 67.13 mm battery pack (open-top height-agnostic cradle, 48 mm
                 open short-side port windows, dual Velcro strap slots INSIDE walls at Y = -2.90 & +60.80!)
               * -Y side: Raspberry Pi 5 + SC1148 (4x captive M2.5 Nyloc bosses), FlySky FS-iA10B (caliper-fitted
                 50.60 x 34.00 mm snug anti-rattle cradle w/ corner+center front stops, open antenna gaps, no forks),
                 Pololu #2806 (2x Ø4.80x3.36 mm M2 Nyloc standoff bosses clearing all 2.0 mm underside solder pins!), RPM
  Solid 3 — P4_Camera_Mount_12deg   (24.5  x 89.0  x 70.76 mm, N=589)  [X = +288.00 .. +312.50, Z = 14.24 .. 85.00]
            -> Monolithic 1-piece fixed 12.0 deg downward mount (+45.0 mm optical center above Z=18.28 deck top),
               4x Ø3.80 self-supporting teardrop bores for M2x6.6 FPV dampers, 44 deg Gothic under-arch
               merged straight into the peaked 22 mm central rear-connector cutout, 4x round M3x18 Nyloc bolts!
"""

import math
from build123d import *

PARAMS = {
    # ==========================================================================
    # 1. Master Chassis & design_6_hybrid_keylock_v2 Interface Datums (mm)
    #    (Update front_spacer_x_mm with final caliper-verified spacing before final print!)
    # ==========================================================================
    "rear_spacer_x_mm": 0.00,             # Rear #9039 (M3) spacer centerline
    "front_spacer_x_mm": 323.00,          # Front #9038 (M1) spacer centerline (single parametric datum!)
    "spacer_bolt_y_mm": 32.00,            # Y = +/-32.00 mm brass insert pitch (64.0 mm) on both spacers
    "spacer_wing_half_y_mm": 39.80,       # 79.60 mm spacer top width (100% covered!)
    "keybar_half_y_mm": 23.12,            # Dual-Hex Keybar stadium span (+/-23.12 mm)
    "deck_x_min_mm": -7.80,               # Rear overhang limit (-7.8 >= -8.0 mm M3-Lip)
    "deck_x_max_mm": 332.20,              # Covers Front #9038 spacer column (+9.20 -> 332.20 <= 334 mm)
    "tower_pad_thick_mm": 3.68,           # N=30 exact (0.20+29*0.12)! + 0.50 washer + M3x12 -> tip @ Z=-7.82 (+0.66 above Rear -8.48!)
    "tower_pad_half_y_mm": 41.00,         # 82.00 mm wide (> 79.60 mm spacer wings)
    "rear_pad_x_max_mm": 11.00,           # Covers Rear spacer column (+9.40 mm) & Keybar completely
    "front_pad_x_min_mm": 313.00,         # Covers Front spacer column (323 - 9.20 = 313.80 mm) & Keybar
    "m3_clear_dia_mm": 3.40,              # Precision ROUND M3 clearance hole everywhere (ZERO slots!)
    "m25_clear_dia_mm": 2.80,             # Precision ROUND M2.5 clearance hole for Pi 5 bosses
    "m2_clear_dia_mm": 2.30,              # Precision ROUND M2 clearance hole for Pololu #2806 bosses
    # DIN 985 Nyloc Locknut Captive Hex Trap Specs (B0D817NBYV kit; zero-spin PETG compression!)
    "m3_nyloc_af_mm": 5.70,               # Snug zero-spin trap for 5.50 AF x 4.00 H DIN 985 M3 Nyloc (R_ac=3.291)
    "m25_nyloc_af_mm": 5.20,              # Snug zero-spin trap for 5.00 AF x 3.50 H DIN 985 M2.5 Nyloc (R_ac=3.002)
    "m2_nyloc_af_mm": 4.20,               # Snug zero-spin trap for 4.00 AF x 3.00 H DIN 985 M2 Nyloc (R_ac=2.425)
    "rail_nut_seat_z_mm": 5.96,           # N=49 exact! Underside M3 Nyloc seat Z=5.96 (+ 2-layer 0.12 Prusa bridge 5.96..6.20, N=49..51)
    "initial_layer_h_mm": 0.20,           # Exact Bambu Lab P2S 0.20 mm initial layer height
    "layer_h_mm": 0.12,                   # Exact Bambu Lab P2S 0.12 mm layer height (matching design_6_hybrid_keylock_v2!)

    # ==========================================================================
    # 2. Stiffened 100% Symmetric Two-Piece Long-Overlap Honeycomb Bottom Rails (Z = 0..14.24 mm)
    # ==========================================================================
    "rail_height_mm": 14.24,              # N=118 exact (0.20+117*0.12; +37.7% beam bending stiffness!)
    "rail_floor_mm": 4.04,                # N=33 exact! Honeycomb central floor web (Z = 0.00 .. 4.04 mm)
    "rail_outer_half_y_mm": 45.00,        # 90.00 mm 100% symmetric rail width (13.0 mm inside 103 mm M8 tires!)
    "rear_beam_in_y_mm": 35.00,           # Rear outer shear beams: |Y| = 35.00 .. 45.00 (10.00 mm -> 2.15 mm walls!)
    "splice_lat_clear_mm": 0.15,          # 0.15 mm/side real-world PETG slip clearance
    "front_beam_out_y_mm": 34.85,         # Front inner shear beams: |Y| = 23.00 .. 34.85 (11.85 mm thick)
    "front_beam_in_y_mm": 23.00,          # 46.00 mm wide central honeycomb bay inside splice!
    "splice_front_wall_mm": 4.00,         # 4.00 mm solid Front compression wall (|Y|=30.85..34.85) -> M3x20 SHCS!
    "rear_rail_x_max_mm": 218.20,         # Rear rail length = 226.00 mm (30 mm P2S bed margin!)
    "front_rail_x_min_mm": 97.20,         # Front rail length = 235.00 mm (21 mm P2S bed margin!)
    "rear_floor_x_max_mm": 96.80,         # 0.40 mm axial clearance behind Front rail tip (stops at X=218.20!)
    # 45-deg horizontal V-key interlock along full splice (0.000 mm bottom bearing contact, 0.24 mm upper slip)
    "vkey_z_bot_mm": 1.64,                # N=13 exact! Groove bottom on |Y|=34.85 is Z=1.79 mm (>= 1.79 mm bottom wall!)
    "vkey_half_h_mm": 0.96,               # 8*0.12 exact! Rear key spans Z = 1.64..3.56 (N=13..29; apex at |Y|=34.04, Z=2.60 N=21)
    "vkey_clear_mm": 0.24,                # 2*0.12 exact! Groove top = 3.89 mm -> 2.05 mm solid land below Ø3.40 bore (5.94)!
    # 8x Horizontal Splice Fasteners (4 per side; >= 15.0 mm clear of ALL vertical deck locknuts!)
    "splice_bolt_xs_mm": (109.00, 150.00, 170.00, 195.00),
    "splice_bolt_z_mm": 7.64,             # N=63 exact! Lower hex apex Z=4.349 (> 4.04 floor, 0 tangency!); 43 deg roof @ 12.342 (1.90 roof!)
    "splice_roof_deg": 43.00,             # 43.0 deg from vertical (< 45 deg -> 0.000% unsupported overhang!)
    # Honeycomb geometry on Bottom Rails (pure 6-plane regular hex lattice)
    "rail_hex_af_mm": 11.40,
    "rail_hex_web_mm": 2.60,

    # ==========================================================================
    # 3. Stiffened Single-Piece Quick-Release Honeycomb Electronics Shell (p4_honeycomb_deck)
    # ==========================================================================
    "shell_x_min_mm": 11.00,              # 7.0 mm clear ahead of Rear Spacer Ø8.0 driver!
    "shell_x_max_mm": 244.00,             # 233.00 mm length (23 mm P2S bed margin!)
    "shell_half_y_mm": 70.00,             # 140.00 mm mid-tub width (<= 140.5 mm M6a!)
    "shell_front_half_y_mm": 45.00,       # 90.00 mm front neck flush w/ Front Rail for X >= 239.5 (<= 95 mm M8!)
    "shell_taper_x_start_mm": 230.00,     # Full 140 mm width past Pi 5 front (229.5) -> 90 mm at X = 239.5!
    "shell_taper_x_end_mm": 239.50,
    "shell_floor_mm": 4.04,               # N=33 exact on bed! (+41.3% stiffer 4.04 mm floor, Z = 14.24 .. 18.28 mm; M3x18 locknuts!)
    "shell_rim_t_neg_mm": 3.50,           # 3.50 mm -Y perimeter rim (Y = -70.0 .. -66.5 -> 0.50 mm clear of Pi bosses!)
    "shell_rim_t_pos_mm": 2.50,           # 2.50 mm +Y outer rim (Y = +67.5 .. +70.0 -> clears +Y battery straps!)
    "shell_rim_t_rear_mm": 3.00,          # 3.00 mm rear lip (X = 11.0 .. 14.0 -> +1.0 mm clear of rear bolt driver!)
    "shell_rim_h_mm": 6.48,               # 54*0.12 exact! Mid-body rim Z_bed = 10.52 (N=87), Z = 18.28 .. 24.76 mm
    "shell_pi_rim_h_mm": 3.00,            # 25*0.12 exact! Low -Y Pi 5 port rim Z_bed = 7.04 (N=58), Z = 21.28 (3.48 mm below Pi 5 PCB!)
    # 6x Symmetric (Y = +/-40.00 mm!) Precision ROUND Top-Access Deck-to-Rail M3x18 Bolts
    # (4x into Rear Rail, 2x into Front Rail — zero outrigger lug needed!)
    "shell_rear_bolts_xy": ((19.00, -40.00), (19.00, +40.00), (135.00, -40.00), (210.00, +40.00)),
    "shell_front_bolts_xy": ((236.00, -40.00), (236.00, +40.00)),
    # Honeycomb geometry on Upper Shell
    "shell_hex_af_mm": 12.00,
    "shell_hex_web_mm": 2.60,

    # ==========================================================================
    # 4. v1 Electronics Packaging on Honeycomb Shell (Deck Top Plane Z = 18.28 mm)
    # ==========================================================================
    # 1. User-Owned Battery Pack (144.32 x 67.13 mm, short-side ports, height-agnostic open-top cradle)
    #    Cavity = 145.32 x 68.13 mm (+1.0 mm fit clearance); 48.0 mm open port windows on BOTH short ends!
    "batt_x_min_mm": 25.00,
    "batt_x_max_mm": 170.32,              # 145.32 mm (+1.0 mm fit); 35.7+ mm open forward port corridor to 206!
    "batt_y_min_mm": -5.13,
    "batt_y_max_mm": 63.00,               # 68.13 mm (+1.0 mm fit)
    "batt_wall_t_mm": 2.60,
    "batt_wall_h_mm": 12.00,              # 100*0.12 exact! 12.0 mm vibration-damped cradle (Z_bed=16.04 N=133, Z=18.28..30.28)
    "batt_port_y_min_mm": 5.00,           # 48.0 mm wide open central port window on BOTH short ends (Y = +5..+53)
    "batt_port_y_max_mm": 53.00,
    "batt_strap_xs_mm": (60.00, 127.00),  # Aligned directly over dedicated Bottom Rail pass-through portals!
    "batt_strap_ys_mm": (-2.90, +60.80),  # INSIDE cradle walls (-4.8..-1.0 & +58.9..+62.7 -> zero tenting over divider!)
    "batt_strap_len_x_mm": 20.00,
    "batt_strap_w_y_mm": 3.80,
    "rail_strap_portal_y0_mm": -8.50,     # Aligned Rear & Front Rail pass-through portals (centered under Y=-2.90!)
    "rail_strap_portal_y1_mm": +2.50,

    # 2. Pololu #2806 4-Ch RC Servo Mux (24.64 x 24.64 x 1.02 mm PCB; 2x Ø2.18 M2 holes @ 19.05 mm pitch, 2.794 edge inset;
    #    soldered header pins protrude 2.0 mm below PCB! Mounted on 2x Ø4.80x3.36 mm M2 Nyloc bosses -> +1.36 mm pin air gap!)
    "pololu_x_min_mm": 25.50,             # PCB X = 25.50..50.14 (+2.50 mm clear of (19.0,-40.0) Ø8.0 driver & drop chutes!)
    "pololu_size_mm": 24.64,              # Exact official Pololu 0J2021 / rcm01b board size (0.970" x 0.970")
    "pololu_y_min_mm": -65.50,            # PCB Y = -65.50..-40.86 (+1.00 mm clear of -Y rim; bosses at Y=-62.70 outboard of rail!)
    "pololu_hole_inset_mm": 2.794,        # Exact official Pololu 0J2021 / 0J1009 DXF edge inset (110 mil)
    "pololu_hole_pitch_mm": 19.05,        # Exact official Pololu 0J2021 / 0J1009 DXF pitch (750 mil)
    "pololu_boss_od_mm": 4.80,            # R=2.40 mm clears closest S4 solder pin (4.016 mm c-c) by +1.62 mm (+0.62 to Ø2.0 dome!)
    "pololu_boss_h_mm": 3.36,             # 28*0.12 exact! Z_bed=7.40 N=61 -> +1.36 mm air below 2.0 mm underside solder pins!
    "pololu_nut_seat_z_mm": 18.04,        # Z_bed=3.80 N=31 exact inside 4.04 mm solid floor! M2x8 SHCS -> +0.38..0.68 past Nyloc!
    # Dual unobstructed outboard wire drop chutes (5.5 mm clear of 90 mm rail & 2.0 mm clear of splice heads!)
    "rear_drop_x0_mm": 14.50,             # Motor-phase / Pololu rear-right drop chute (X = 14.5..22.0)
    "rear_drop_x1_mm": 22.00,
    "rear_drop_y0_mm": -64.00,
    "rear_drop_y1_mm": -50.50,
    "mid_drop_x0_mm": 55.00,              # Servo / ESC mid-right drop chute between Pololu & FS-iA10B (3.1 mm to Rx wall!)
    "mid_drop_x1_mm": 71.00,
    "mid_drop_y0_mm": -64.00,
    "mid_drop_y1_mm": -50.50,

    # 3. Hobbywing RPM Sensor (86060041: 23.0 x 10.0 x 2.0 mm -> 24.0 x 10.8 mm split-tab bay, Rear -Y Inboard)
    #    Positioned over the 10.2 mm open under-deck Rear Rail plenum (|Y| < 35.0) for unobstructed zip ties!
    "rpm_x_min_mm": 25.00,
    "rpm_len_mm": 24.00,                  # X = 25.00 .. 49.00 mm
    "rpm_y_min_mm": -31.50,
    "rpm_wid_mm": 10.80,                  # Y = -31.50 .. -20.70 (zip-tie slots -32.6 & -19.6 strictly inside -35!)
    "rpm_wall_t_mm": 2.00,
    "rpm_wall_h_mm": 4.20,                # 35*0.12 exact! (Z_bed=8.24 N=68)

    # 4. FlySky FS-iA10B Receiver (Caliper-verified 50.60 x 34.00 x 14.7 mm -> 51.10 x 34.50 mm snug anti-rattle cradle)
    #    PWM headers face REARWARD (-X) into 26.36 mm corridor to Pololu; antennas exit FORWARD (+X) w/ corner+center stops!
    "rx_x_min_mm": 76.50,                 # 26.36 mm clear ahead of Pololu PCB (50.14) for rearward PWM plugs!
    "rx_len_mm": 51.10,                   # X = 76.50 .. 127.60 mm (+0.50 mm snug anti-rattle fit for 50.60 mm caliper length!)
    "rx_y_min_mm": -66.50,                # Merged flush against -Y rim (-70..-66.5) -> Y_max = -32.00 mm
    "rx_wid_mm": 34.50,                   # +0.50 mm snug anti-rattle fit for 34.00 mm caliper width!
    "rx_wall_t_mm": 2.40,
    "rx_wall_h_mm": 7.08,                 # 59*0.12 exact! (Z_bed=11.12 N=92)
    "rx_front_stop_h_mm": 3.60,           # 30*0.12 exact! (Z_bed=7.64 N=63 -> clears Pi 5 microSD finger zone!)
    "rx_rear_curb_h_mm": 1.44,            # 12*0.12 exact! (Z_bed=5.48 N=45 -> catches Rx case bezel below PWM plugs!)

    # 5. Raspberry Pi 5 (85.0 x 56.0 mm, 58.0 x 49.0 mm pitch) + Active Cooler (SC1148) on Front -Y!
    #    USB-C & BOTH micro-HDMIs face outward (-Y = -66.0) over stepped Z=21.28 rim;
    #    4x USB-A & RJ45 face FORWARD (+X = 229.5) into 58.5 mm wide-open corridor to Camera Mount!
    "pi_x_min_mm": 144.50,                # 18.5 mm open rear microSD pull-out bay behind Pi 5!
    "pi_x_max_mm": 229.50,                # 58.5 mm forward USB-A/RJ45 corridor to Camera Mount (288.0)!
    "pi_y_min_mm": -66.00,                # Outward -Y port face; 4.0 mm inside -70.0 mid-tub edge!
    "pi_y_max_mm": -10.00,                # 2.27 mm clear of Battery -Y divider wall (-7.73 mm)!
    "pi_hole_offset_mm": 3.50,            # Exact RPi5 spec: holes at (148.0/206.0, -62.5/-13.5)
    "pi_pitch_x_mm": 58.00,
    "pi_pitch_y_mm": 49.00,
    "pi_boss_h_mm": 6.48,                 # 54*0.12 exact! (>= 6.0 mm clears SC1148 push-pins; Z_bed=10.52 N=87, PCB Z=24.76)
    "pi_boss_od_mm": 7.00,                # R = 3.50 mm flush w/ 3.50 mm PCB inset (2.10 mm wall around Ø2.80!)
    "pi_boss_base_od_mm": 10.00,          # R = 5.00 mm collar (Z_bed=4.04..5.12 N=42) -> 2.00 mm corner wall on M2.5 Nyloc!
    "pi_nut_seat_z_mm": 19.00,            # Z_bed=4.76 (N=39 exact!) + 2-layer 0.12 Prusa bridge (4.76..5.00 N=39..41); tips +0.62!

    # ==========================================================================
    # 5. Monolithic 1-Piece Fixed 12.0 deg Camera Mount (p4_camera_mount_12deg)
    # ==========================================================================
    "cam_base_x_min_mm": 288.00,          # 58.5 mm ahead of Pi 5 PCB!
    "cam_base_x_max_mm": 312.50,          # 6.5 mm behind Front Spacer Ø8.0 driver (X = 319.0)!
    "cam_base_half_y_mm": 44.50,          # 89.00 mm wide (sits flush inside 90.0 mm Front Rail!)
    "cam_base_flange_z_mm": 4.04,         # N=33 exact! Flush w/ Z_DECK_TOP=18.28! + 0.50 washer + M3x18 into Front Nylocs!
    "cam_bolt_xs_mm": (294.00, 306.50),   # 4x precision ROUND M3 holes (ZERO slots!)
    "cam_bolt_y_mm": 37.50,               # 6.0 mm clear of buttress outer face (27.5); >= 3.2 mm Front Rail walls!
    "cam_tilt_deg": 12.00,                # Permanently locked 12.0 deg downward pitch (1 solid piece!)
    "cam_opt_x_front_mm": 306.20,         # Optical center on front face of 12 deg baffle
    "cam_opt_z_above_deck_mm": 45.00,     # 375*0.12 exact! +45.00 mm above Honeycomb Deck floor top (18.28 -> 63.28)!
    "cam_baffle_t_mm": 4.40,              # Rigid 4.40 mm tilted baffle plate
    "cam_top_z_mm": 85.00,                # Z_bed=70.76 (N=589 exact: 0.20+588*0.12 = 70.76 -> 14.24+70.76 = 85.00 mm!)
    "cam_buttress_y_in_mm": 22.00,        # 44.0 mm clear inner span (3.1 mm clear of Ø3.80 damper holes!)
    "cam_buttress_y_out_mm": 27.50,       # 5.50 mm thick solid swept side buttresses
    "cam_damper_pitch_mm": 34.00,         # 4x M2 x 6.6 mm FPV silicone dampers (38x38 ELP AR0234 PCB)
    "cam_damper_bore_mm": 3.80,           # Self-supporting 45 deg teardrop bore (43.8 deg max world OH!)
    "cam_cutout_half_y_mm": 11.00,        # 22.0 mm wide peaked-arch rear PCB / 4P-2.0mm USB relief cutout
}

P = PARAMS
Z_RAIL_TOP = P["rail_height_mm"]                         # 14.24 mm (N=118)
Z_DECK_TOP = Z_RAIL_TOP + P["shell_floor_mm"]            # 18.28 mm (Deck Z_bed=4.04, N=33)
Z_CAM_OPT = Z_DECK_TOP + P["cam_opt_z_above_deck_mm"]    # 63.28 mm (Cam Z_bed=49.04, N=408)


# ==============================================================================
# Pure-Analytic Geometry Helpers (Plane, Cylinder, Cone ONLY — ZERO BSplines!)
# ==============================================================================

def _chamfer_rect(x0: float, x1: float, y0: float, y1: float, c: float):
    """8-vertex CCW rectangle with equal 45-deg corner chamfers."""
    return [
        (x0 + c, y0), (x1 - c, y0),
        (x1, y0 + c), (x1, y1 - c),
        (x1 - c, y1), (x0 + c, y1),
        (x0, y1 - c), (x0, y0 + c),
    ]


def _hex_pts(cx: float, cy: float, af_mm: float, rot_deg: float = 0.0):
    """6-vertex CCW regular hexagon with exact across-flats af_mm."""
    r_ac = af_mm / math.sqrt(3.0)
    return [
        (
            cx + r_ac * math.cos(math.radians(60.0 * k + rot_deg)),
            cy + r_ac * math.sin(math.radians(60.0 * k + rot_deg)),
        )
        for k in range(6)
    ]


def _generate_hex_centers(x0: float, x1: float, y0: float, y1: float,
                          af: float, web: float, keep_fn):
    """Generate mathematically uniform regular honeycomb centers (rot_deg=0, flats parallel to X)."""
    pitch_y = af + web
    pitch_x = pitch_y * math.sqrt(3.0) / 2.0
    centers = []
    n_col_start = math.floor(x0 / pitch_x) - 1
    n_col_end = math.ceil(x1 / pitch_x) + 1
    n_row_start = math.floor(y0 / pitch_y) - 2
    n_row_end = math.ceil(y1 / pitch_y) + 2
    for ic in range(n_col_start, n_col_end + 1):
        cx = ic * pitch_x
        y_off = 0.5 * pitch_y if (ic % 2 != 0) else 0.0
        for ir in range(n_row_start, n_row_end + 1):
            cy = ir * pitch_y + y_off
            if x0 <= cx <= x1 and y0 <= cy <= y1 and keep_fn(cx, cy):
                centers.append((cx, cy))
    return centers


def _make_y_teardrop_cutter(cx: float, cz: float, y0: float, y1: float, r: float) -> Part:
    """Pure-analytic horizontal Y-axis Cylinder + 45-deg self-supporting +Z teardrop peak."""
    y_min, y_max = min(y0, y1), max(y0, y1)
    length = y_max - y_min
    ym = 0.5 * (y_min + y_max)
    s = r / math.sqrt(2.0)
    peak = r * math.sqrt(2.0)
    pts = [(cx - s, cz + s), (cx, cz + peak), (cx + s, cz + s), (cx, cz)]
    with BuildPart() as bp:
        with Locations(Location((cx, y_min, cz), (-90.0, 0.0, 0.0))):
            Cylinder(radius=r, height=length, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with BuildSketch(Plane.XZ.offset(-ym)):
            with BuildLine():
                Polyline(*pts, close=True)
            make_face()
        extrude(amount=length / 2.0, both=True)
    return bp.part


def _make_y_horiz_nyloc_trap_cutter(cx: float, cz: float, y0: float, y1: float,
                                    af_mm: float, roof_deg: float = 43.0) -> Part:
    """Pure-analytic horizontal Y-axis captive DIN 985 Nyloc hex trap with ZERO unsupported overhangs!"""
    y_min, y_max = min(y0, y1), max(y0, y1)
    length = y_max - y_min
    ym = 0.5 * (y_min + y_max)
    half_af = af_mm / 2.0
    r_ac = af_mm / math.sqrt(3.0)
    z_knee = r_ac / 2.0
    z_bot = cz - r_ac
    z_top_peak = (cz + z_knee) + half_af / math.tan(math.radians(roof_deg))
    pts = [
        (cx, z_bot),
        (cx + half_af, cz - z_knee),
        (cx + half_af, cz + z_knee),
        (cx, z_top_peak),
        (cx - half_af, cz + z_knee),
        (cx - half_af, cz - z_knee),
    ]
    with BuildPart() as bp:
        with BuildSketch(Plane.XZ.offset(-ym)):
            with BuildLine():
                Polyline(*pts, close=True)
            make_face()
        extrude(amount=length / 2.0, both=True)
    return bp.part


def _make_vertical_prusa_nyloc_cutters(cx: float, cy: float, z_bot: float, z_seat: float,
                                       z_top: float, af_mm: float, bore_dia: float,
                                       layer_h: float = 0.12):
    """Return 4 clean pure-analytic non-tangent cutter solids for an underside captive DIN 985 Nyloc
    hex trap + 2-layer Prusa zero-support stepped bridge + precision ROUND clearance through-bore!"""
    r_bore = bore_dia / 2.0
    bw = bore_dia + 0.20
    hw = bw / 2.0
    r_ac = af_mm / math.sqrt(3.0)
    half_af = af_mm / 2.0
    x_clip = r_ac - (hw / half_af) * (r_ac / 2.0)
    assert x_clip > hw + 0.15, f"Step 2 square ({bw}) exceeds hex clip ({2*x_clip:.3f})!"
    ov = min(0.08, 0.4 * layer_h)

    with BuildPart() as bp1:
        with BuildSketch(Plane.XY.offset(z_bot - 1.0)):
            with BuildLine():
                Polyline(*_hex_pts(cx, cy, af_mm, rot_deg=0.0), close=True)
            make_face()
        extrude(amount=(z_seat - z_bot) + 1.0)

    pts_s1 = [
        (cx + r_ac, cy),
        (cx + x_clip, cy + hw),
        (cx - x_clip, cy + hw),
        (cx - r_ac, cy),
        (cx - x_clip, cy - hw),
        (cx + x_clip, cy - hw),
    ]
    with BuildPart() as bp2:
        with BuildSketch(Plane.XY.offset(z_seat - ov)):
            with BuildLine():
                Polyline(*pts_s1, close=True)
            make_face()
        extrude(amount=layer_h + ov)

    with BuildPart() as bp3:
        with Locations((cx, cy, z_seat + layer_h - ov)):
            Box(bw, bw, layer_h + ov, align=(Align.CENTER, Align.CENTER, Align.MIN))

    with BuildPart() as bp4:
        with Locations((cx, cy, z_seat + 2.0 * layer_h - ov)):
            Cylinder(radius=r_bore, height=(z_top - (z_seat + 2.0 * layer_h)) + 1.0 + ov,
                     align=(Align.CENTER, Align.CENTER, Align.MIN))

    return [bp1.part, bp2.part, bp3.part, bp4.part]


def _make_x_teardrop_cutter_local(cy: float, cz: float, x0: float, x1: float, r: float) -> Part:
    """Pure-analytic X-axis Cylinder + 45-deg self-supporting +Z teardrop peak (in local frame)."""
    x_min, x_max = min(x0, x1), max(x0, x1)
    length = x_max - x_min
    xm = 0.5 * (x_min + x_max)
    s = r / math.sqrt(2.0)
    peak = r * math.sqrt(2.0)
    pts = [(cy - s, cz + s), (cy, cz + peak), (cy + s, cz + s), (cy, cz)]
    with BuildPart() as bp:
        with Locations(Location((x_min, cy, cz), (0.0, 90.0, 0.0))):
            Cylinder(radius=r, height=length, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with BuildSketch(Plane.YZ.offset(xm)):
            with BuildLine():
                Polyline(*pts, close=True)
            make_face()
        extrude(amount=length / 2.0, both=True)
    return bp.part


# ==============================================================================
# SOLID 0 — P4_Rear_Rail (X = -7.80 .. +218.20 mm, 226.0 x 90.0 x 14.2 mm, 100% Symmetric!)
# ==============================================================================

def build_rear_rail() -> Part:
    """Build Solid 0: Stiffened 100% Symmetric Rear Honeycomb Bottom Rail (14.20 mm deep, 90.00 mm wide)."""
    x0 = P["deck_x_min_mm"]            # -7.80
    x_pad1 = P["rear_pad_x_max_mm"]    # +11.00
    x_flr1 = P["rear_floor_x_max_mm"]  # +96.80
    x_end = P["rear_rail_x_max_mm"]    # +218.20
    h = Z_RAIL_TOP                     # 14.20
    t_pad = P["tower_pad_thick_mm"]    # 3.60
    t_flr = P["rail_floor_mm"]         # 4.00
    y_out = P["rail_outer_half_y_mm"]  # 45.00
    y_in = P["rear_beam_in_y_mm"]      # 35.00
    y_pad = P["tower_pad_half_y_mm"]   # 41.00

    splice_hole_cutters = []
    for sy in (-1.0, 1.0):
        for bx in P["splice_bolt_xs_mm"]:
            splice_hole_cutters.append(
                _make_y_teardrop_cutter(
                    bx, P["splice_bolt_z_mm"],
                    sy * (y_in - 1.5), sy * (y_out + 1.5),
                    P["m3_clear_dia_mm"] / 2.0,
                )
            )

    deck_nyloc_cutters = []
    for bx, by in P["shell_rear_bolts_xy"]:
        deck_nyloc_cutters.extend(
            _make_vertical_prusa_nyloc_cutters(
                bx, by, 0.0, P["rail_nut_seat_z_mm"], h,
                P["m3_nyloc_af_mm"], P["m3_clear_dia_mm"], P["layer_h_mm"],
            )
        )

    # Regular hex-isogrid cells on Rear Rail floor (X = 15..93, |Y| <= 32.4)
    # Strictly avoiding aligned Battery Strap 1 pass-through portal (X = 48..72, Y = -8.5..+2.5)!
    af = P["rail_hex_af_mm"]
    web = P["rail_hex_web_mm"]
    r_ac = af / math.sqrt(3.0)
    r_flat = af / 2.0
    rpy0, rpy1 = P["rail_strap_portal_y0_mm"], P["rail_strap_portal_y1_mm"]

    def _keep_rear_hex(cx: float, cy: float) -> bool:
        if cx - r_ac < x_pad1 + 4.5 or cx + r_ac > x_flr1 - 4.0:
            return False
        if abs(cy) + r_flat > y_in - 2.6:
            return False
        if (48.0 - r_ac - 2.6) < cx < (72.0 + r_ac + 2.6) and (rpy0 - r_flat - 2.6) < cy < (rpy1 + r_flat + 2.6):
            return False
        return True

    rear_hex_centers = _generate_hex_centers(x_pad1 + 4.0, x_flr1 - 4.0, -y_in, y_in, af, web, _keep_rear_hex)

    with BuildPart() as bp:
        # 1. Solid unbroken flat Z=0 Rear Tower Bearing Pad (X = -7.80 .. +13.0, |Y| <= 41.0, Z = 0..3.60)
        with BuildSketch(Plane.XY):
            with BuildLine():
                Polyline(*_chamfer_rect(x0, x_pad1 + 2.0, -y_pad, y_pad, 3.2), close=True)
            make_face()
        extrude(amount=t_pad)

        # 2. Central Honeycomb Floor Slab (X = 11.0 .. 96.8, |Y| <= 45.0, Z = 0.00 .. 4.00 mm)
        with BuildSketch(Plane.XY):
            with BuildLine():
                Polyline(
                    (x_pad1, -y_pad), (x_pad1 + 4.0, -y_out), (x_flr1, -y_out),
                    (x_flr1, y_out), (x_pad1 + 4.0, y_out), (x_pad1, y_pad),
                    close=True,
                )
            make_face()
        extrude(amount=t_flr)

        # 3. Twin Continuous Full-Depth 14.20 mm x 10.00 mm Outer Shear Beams (X = 11.0 .. 218.2, |Y| = 35..45)
        for sy in (-1.0, 1.0):
            if sy > 0:
                pts_b = [(x_pad1, y_in), (x_end, y_in), (x_end, y_out), (x_pad1 + 4.0, y_out), (x_pad1, y_pad)]
            else:
                pts_b = [(x_pad1, -y_pad), (x_pad1 + 4.0, -y_out), (x_end, -y_out), (x_end, -y_in), (x_pad1, -y_in)]
            with BuildSketch(Plane.XY):
                with BuildLine():
                    Polyline(*pts_b, close=True)
                make_face()
            extrude(amount=h)

        # Transverse stiffening end-rib at rear of splice (X = 92.8 .. 96.8, |Y| <= 35.5, Z = 4.04..9.08 N=75 exact!)
        rib_top_z = 9.08
        with Locations((x_flr1 - 2.0, 0.0, t_flr - 0.5)):
            Box(4.0, 2.0 * (y_in + 0.5), rib_top_z - (t_flr - 0.5), align=(Align.CENTER, Align.CENTER, Align.MIN))

        # 4. Twin Continuous Inward 45-deg Horizontal V-Keys along Splice (X = 99.0 .. 217.0 mm)
        vz0 = P["vkey_z_bot_mm"]
        vh = P["vkey_half_h_mm"]
        vz_mid = vz0 + vh
        vz1 = vz0 + 2.0 * vh
        for sy in (-1.0, 1.0):
            pts_vk = [
                (sy * (y_in + 1.0), vz0),
                (sy * y_in, vz0),
                (sy * (y_in - vh), vz_mid),
                (sy * y_in, vz1),
                (sy * (y_in + 1.0), vz1),
            ]
            if sy < 0:
                pts_vk = list(reversed(pts_vk))
            with BuildSketch(Plane.YZ.offset(99.0)):
                with BuildLine():
                    Polyline(*pts_vk, close=True)
                make_face()
            extrude(amount=217.0 - 99.0)

        # 5. Cut Signature Hex-Isogrid Honeycomb Cells through Rear Rail Floor!
        for hcx, hcy in rear_hex_centers:
            with BuildSketch(Plane.XY.offset(-1.0)):
                with BuildLine():
                    Polyline(*_hex_pts(hcx, hcy, af, rot_deg=0.0), close=True)
                make_face()
            extrude(amount=t_flr + 2.0, mode=Mode.SUBTRACT)

        # Aligned Battery Strap 1 Pass-Through Portal (X = 48.0 .. 72.0, Y = -8.5 .. +2.5)
        with BuildSketch(Plane.XY.offset(-1.0)):
            with BuildLine():
                Polyline(*_chamfer_rect(48.0, 72.0, rpy0, rpy1, 2.5), close=True)
            make_face()
        extrude(amount=t_flr + 2.0, mode=Mode.SUBTRACT)

        # 6. Rear Spacer Precision ROUND M3 Clearance Holes at (X = 0.0, Y = +/-32.00 mm)
        for sy in (-1.0, 1.0):
            with Locations((P["rear_spacer_x_mm"], sy * P["spacer_bolt_y_mm"], -1.0)):
                Cylinder(radius=P["m3_clear_dia_mm"] / 2.0, height=t_pad + 3.0,
                         align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        # 7. 4x Underside Captive DIN 985 M3 Nyloc Traps + Prusa Stepped Bridges (Quick-Release Deck!)
        for nc in deck_nyloc_cutters:
            add(nc, mode=Mode.SUBTRACT)

        # 8. 8x Precision ROUND Horizontal M3x20 Splice Through-Holes (45 deg teardrop peaks!)
        for hc in splice_hole_cutters:
            add(hc, mode=Mode.SUBTRACT)

    part = bp.part
    part.label = "P4_Rear_Rail"
    part.color = Color(0.20, 0.34, 0.50)
    return part


# ==============================================================================
# SOLID 1 — P4_Front_Rail (X = +97.20 .. +332.20 mm, 235.0 x 90.0 x 14.2 mm, 100% Symmetric!)
# ==============================================================================

def build_front_rail() -> Part:
    """Build Solid 1: Stiffened 100% Symmetric Front Honeycomb Bottom Rail (14.20 mm deep, 90.00 mm wide)."""
    x_start = P["front_rail_x_min_mm"]     # 97.20
    x_spl1 = P["rear_rail_x_max_mm"]       # 218.20 (exact 0.000 mm axial shoulder contact!)
    x_cam0 = P["cam_base_x_min_mm"] - 1.0  # 287.00
    x_pad0 = P["front_pad_x_min_mm"]       # 313.00
    x_end = P["deck_x_max_mm"]             # 332.20
    h = Z_RAIL_TOP                         # 14.20
    t_pad = P["tower_pad_thick_mm"]        # 3.60
    t_flr = P["rail_floor_mm"]             # 4.00
    y_out = P["rail_outer_half_y_mm"]      # 45.00
    y_b_in = P["rear_beam_in_y_mm"]        # 35.00
    y_f_out = P["front_beam_out_y_mm"]     # 34.85
    y_f_in = P["front_beam_in_y_mm"]       # 23.00
    y_nut_seat = y_f_out - P["splice_front_wall_mm"]  # 30.85 (4.00 mm solid compression wall!)
    y_pad = P["tower_pad_half_y_mm"]       # 41.00

    splice_cutters = []
    for sy in (-1.0, 1.0):
        for bx in P["splice_bolt_xs_mm"]:
            splice_cutters.append(
                _make_y_teardrop_cutter(
                    bx, P["splice_bolt_z_mm"],
                    sy * (y_nut_seat - 0.5), sy * (y_f_out + 0.8),
                    P["m3_clear_dia_mm"] / 2.0,
                )
            )
            splice_cutters.append(
                _make_y_horiz_nyloc_trap_cutter(
                    bx, P["splice_bolt_z_mm"],
                    sy * (y_f_in - 0.8), sy * y_nut_seat,
                    P["m3_nyloc_af_mm"], roof_deg=P["splice_roof_deg"],
                )
            )

    top_nyloc_locs = list(P["shell_front_bolts_xy"]) + [
        (cx, sy * P["cam_bolt_y_mm"])
        for cx in P["cam_bolt_xs_mm"] for sy in (-1.0, 1.0)
    ]
    vertical_nyloc_cutters = []
    for bx, by in top_nyloc_locs:
        vertical_nyloc_cutters.extend(
            _make_vertical_prusa_nyloc_cutters(
                bx, by, 0.0, P["rail_nut_seat_z_mm"], h,
                P["m3_nyloc_af_mm"], P["m3_clear_dia_mm"], P["layer_h_mm"],
            )
        )

    # Regular hex-isogrid cells on Front Rail central floor (X = 102..283)
    # Strictly avoiding aligned Battery Strap 2 pass-through portal (X = 115..139, Y = -8.5..+2.5)!
    af = P["rail_hex_af_mm"]
    web = P["rail_hex_web_mm"]
    r_ac = af / math.sqrt(3.0)
    r_flat = af / 2.0
    fpy0, fpy1 = P["rail_strap_portal_y0_mm"], P["rail_strap_portal_y1_mm"]

    def _keep_front_hex(cx: float, cy: float) -> bool:
        if cx - r_ac < x_start + 4.5 or cx + r_ac > x_cam0 - 4.0:
            return False
        y_lim = (y_f_in - 2.6) if (cx - r_ac < x_spl1 + 3.0) else (y_b_in - 2.6)
        if abs(cy) + r_flat > y_lim:
            return False
        if (115.0 - r_ac - 2.6) < cx < (139.0 + r_ac + 2.6) and (fpy0 - r_flat - 2.6) < cy < (fpy1 + r_flat + 2.6):
            return False
        return True

    front_hex_centers = _generate_hex_centers(x_start + 4.0, x_cam0 - 4.0, -y_b_in, y_b_in, af, web, _keep_front_hex)

    with BuildPart() as bp:
        # 1. Central Honeycomb Floor Slab across splice (X = 97.2 .. 220.0, |Y| <= 34.85, Z = 0..4.00)
        with BuildSketch(Plane.XY):
            with BuildLine():
                Polyline(
                    (x_start, -y_f_out), (x_spl1 + 2.0, -y_f_out),
                    (x_spl1 + 2.0, y_f_out), (x_start, y_f_out), close=True,
                )
            make_face()
        extrude(amount=t_flr)

        # 2. Front Main Floor Slab ahead of splice (X = 218.2 .. 313.0, |Y| <= 45.0, Z = 0..4.00)
        with BuildSketch(Plane.XY):
            with BuildLine():
                Polyline(
                    (x_spl1, -y_out), (x_pad0 - 2.0, -y_out), (x_pad0, -(y_out - 2.0)),
                    (x_pad0, y_out - 2.0), (x_pad0 - 2.0, y_out), (x_spl1, y_out), close=True,
                )
            make_face()
        extrude(amount=t_flr)

        # 3. Twin Full-Depth 14.20 mm Inner Splice Shear Beams (X = 97.2 .. 222.0, |Y| = 23.00 .. 34.85)
        for sy in (-1.0, 1.0):
            y0, y1 = (y_f_in, y_f_out) if sy > 0 else (-y_f_out, -y_f_in)
            with BuildSketch(Plane.XY):
                with BuildLine():
                    Polyline((x_start, y0), (x_spl1 + 4.0, y0), (x_spl1 + 4.0, y1), (x_start, y1), close=True)
                make_face()
            extrude(amount=h)

        # 4. Twin Full-Depth 14.20 mm x 10.00 mm Symmetric Front Outer Beams (X = 218.20 .. 313.0, |Y| = 35..45)
        for sy in (-1.0, 1.0):
            if sy > 0:
                pts_fb = [
                    (x_spl1, y_f_in), (x_spl1 + 8.0, y_b_in), (x_pad0, y_b_in),
                    (x_pad0, y_out - 2.0), (x_pad0 - 2.0, y_out), (x_spl1, y_out),
                ]
            else:
                pts_fb = [
                    (x_spl1, -y_out), (x_pad0 - 2.0, -y_out), (x_pad0, -(y_out - 2.0)),
                    (x_pad0, -y_b_in), (x_spl1 + 8.0, -y_b_in), (x_spl1, -y_f_in),
                ]
            with BuildSketch(Plane.XY):
                with BuildLine():
                    Polyline(*pts_fb, close=True)
                make_face()
            extrude(amount=h)

        # 5. Solid Camera Mount Landing Shelf (X = 287.0 .. 313.0, |Y| <= 45.0, Z = 0.0 .. 14.20 mm)
        with BuildSketch(Plane.XY):
            with BuildLine():
                Polyline(
                    (x_cam0, -y_out), (x_pad0 - 2.0, -y_out), (x_pad0, -(y_out - 2.0)),
                    (x_pad0, y_out - 2.0), (x_pad0 - 2.0, y_out), (x_cam0, y_out), close=True,
                )
            make_face()
        extrude(amount=h)

        # Lightweighting central airway cutout inside Camera Shelf strictly AHEAD of baffle root
        with BuildSketch(Plane.XY.offset(-1.0)):
            with BuildLine():
                Polyline(*_chamfer_rect(299.5, 309.5, -16.0, 16.0, 3.0), close=True)
            make_face()
        extrude(amount=h + 2.0, mode=Mode.SUBTRACT)

        # 6. Solid Unbroken Flat Z=0 Front Tower Bearing Pad (X = 311.0 .. 332.2, |Y| <= 41.0, Z = 0..3.60)
        with BuildSketch(Plane.XY):
            with BuildLine():
                Polyline(*_chamfer_rect(x_pad0 - 2.0, x_end, -y_pad, y_pad, 3.2), close=True)
            make_face()
        extrude(amount=t_pad)

        # 7. Cut Mating 45-deg Horizontal V-Grooves into Front Inner Shear Beams (|Y| = 34.85)
        vz0 = P["vkey_z_bot_mm"]
        vh = P["vkey_half_h_mm"]
        vc = P["vkey_clear_mm"]
        lat = P["splice_lat_clear_mm"]
        z_bot_f = vz0 + lat
        y_apex = (P["rear_beam_in_y_mm"] - vh) - vc
        z_apex = (vz0 + vh) + vc
        z_top_f = z_apex + (y_f_out - y_apex)
        for sy in (-1.0, 1.0):
            pts_grv = [
                (sy * (y_f_out + 1.0), z_bot_f),
                (sy * y_f_out, z_bot_f),
                (sy * y_apex, z_apex),
                (sy * y_f_out, z_top_f),
                (sy * (y_f_out + 1.0), z_top_f),
            ]
            if sy < 0:
                pts_grv = list(reversed(pts_grv))
            with BuildSketch(Plane.YZ.offset(x_start - 0.5)):
                with BuildLine():
                    Polyline(*pts_grv, close=True)
                make_face()
            extrude(amount=(x_spl1 - x_start) + 0.5, mode=Mode.SUBTRACT)

        # 8. Cut Signature Hex-Isogrid Honeycomb Cells through Front Rail Floor!
        for hcx, hcy in front_hex_centers:
            with BuildSketch(Plane.XY.offset(-1.0)):
                with BuildLine():
                    Polyline(*_hex_pts(hcx, hcy, af, rot_deg=0.0), close=True)
                make_face()
            extrude(amount=t_flr + 2.0, mode=Mode.SUBTRACT)

        # Aligned Battery Strap 2 Pass-Through Portal (X = 115.0 .. 139.0, Y = -8.5 .. +2.5)
        with BuildSketch(Plane.XY.offset(-1.0)):
            with BuildLine():
                Polyline(*_chamfer_rect(115.0, 139.0, fpy0, fpy1, 2.5), close=True)
            make_face()
        extrude(amount=t_flr + 2.0, mode=Mode.SUBTRACT)

        # 9. Front Spacer Precision ROUND M3 Clearance Holes at (X = 323.0, Y = +/-32.00 mm)
        for sy in (-1.0, 1.0):
            with Locations((P["front_spacer_x_mm"], sy * P["spacer_bolt_y_mm"], -1.0)):
                Cylinder(radius=P["m3_clear_dia_mm"] / 2.0, height=t_pad + 3.0,
                         align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        # 10. 6x Underside Captive DIN 985 M3 Nyloc Traps (2x Front Deck @ +/-40 + 4x Camera Mount)
        for nc in vertical_nyloc_cutters:
            add(nc, mode=Mode.SUBTRACT)

        # 11. 8x Horizontal Splice Precision ROUND Bores + Inboard Captive DIN 985 M3 Nyloc Traps
        for sc in splice_cutters:
            add(sc, mode=Mode.SUBTRACT)

    part = bp.part
    part.label = "P4_Front_Rail"
    part.color = Color(0.28, 0.46, 0.66)
    return part


# ==============================================================================
# SOLID 2 — P4_Honeycomb_Deck (Stiffened 140 mm Quick-Release Hex-Isogrid Shell)
# ==============================================================================

def _shell_outer_profile_pts():
    """Symmetric CCW outer planform of single-piece Honeycomb Shell (X = 11.0 .. 244.0, Y = +/-70.0 mm).
    Holds full 140.00 mm width past Pi 5 front edge (229.0) to X = 229.50, then tapers symmetrically
    to 90.00 mm (|Y| <= 45.0) at X = 239.50 (< 240.0 mm M8 front tire keep-out!).
    """
    x0 = P["shell_x_min_mm"]           # 11.00
    x1 = P["shell_x_max_mm"]           # 244.00
    xt0 = P["shell_taper_x_start_mm"]  # 229.50
    xt1 = P["shell_taper_x_end_mm"]    # 239.50
    ym = P["shell_half_y_mm"]          # 70.00
    yf = P["shell_front_half_y_mm"]    # 45.00
    c = 3.00
    return [
        (x0 + c, -ym), (xt0, -ym), (xt1, -yf), (x1 - c, -yf),
        (x1, -(yf - c)), (x1, yf - c), (x1 - c, yf), (xt1, yf),
        (xt0, ym), (x0 + c, ym),
        (x0, ym - c), (x0, -(ym - c)),
    ]


def build_honeycomb_deck() -> Part:
    """Build Solid 2: Stiffened 140 mm Quick-Release Hex-Isogrid Electronics Shell (233 x 140 x 16.0 mm).
    Houses the user-owned 144.32 x 67.13 mm battery pack (+Y, short-side ports facing forward),
    Raspberry Pi 5 + Active Cooler on 4x captive M2.5 Nyloc bosses (-Y front), FlySky FS-iA10B (-Y mid),
    Pololu #2806 (-Y rear), and Hobbywing RPM sensor (-Y rear inboard over open plenum)!"""
    z0 = Z_RAIL_TOP                     # 14.20 mm
    t_flr = P["shell_floor_mm"]         # 4.00 mm
    z_flr = Z_DECK_TOP                  # 18.20 mm
    x0 = P["shell_x_min_mm"]            # 11.00
    x1 = P["shell_x_max_mm"]            # 244.00
    xt0 = P["shell_taper_x_start_mm"]   # 229.50
    xt1 = P["shell_taper_x_end_mm"]     # 239.50
    ym = P["shell_half_y_mm"]           # 70.00
    yf = P["shell_front_half_y_mm"]     # 45.00
    rt_neg = P["shell_rim_t_neg_mm"]    # 3.50 (-Y rim: Y = -70..-66.5 -> 0.50 mm clear of Pi bosses!)
    rt_pos = P["shell_rim_t_pos_mm"]    # 2.50 (+Y rim: Y = +67.5..+70.0 -> clears +Y battery straps!)
    rt_rear = P["shell_rim_t_rear_mm"]  # 3.00 (Rear lip: X = 11.0..14.0)
    rh = P["shell_rim_h_mm"]            # 6.40 -> top Z = 24.60
    rh_pi = P["shell_pi_rim_h_mm"]      # 3.00 -> top Z = 21.20 (3.40 mm below Pi 5 PCB!)

    pi_xs = (P["pi_x_min_mm"] + P["pi_hole_offset_mm"],
             P["pi_x_min_mm"] + P["pi_hole_offset_mm"] + P["pi_pitch_x_mm"])
    pi_ys = (P["pi_y_min_mm"] + P["pi_hole_offset_mm"],
             P["pi_y_min_mm"] + P["pi_hole_offset_mm"] + P["pi_pitch_y_mm"])
    all_deck_bolts = list(P["shell_rear_bolts_xy"]) + list(P["shell_front_bolts_xy"])

    # Pre-build 4x Pi 5 underside captive DIN 985 M2.5 Nyloc traps w/ 2-layer Prusa stepped bridges!
    pi_nyloc_cutters = []
    for bx in pi_xs:
        for by in pi_ys:
            pi_nyloc_cutters.extend(
                _make_vertical_prusa_nyloc_cutters(
                    bx, by, z0, P["pi_nut_seat_z_mm"], z_flr + P["pi_boss_h_mm"],
                    P["m25_nyloc_af_mm"], P["m25_clear_dia_mm"], P["layer_h_mm"],
                )
            )

    # Pre-build 2x Pololu #2806 underside captive DIN 985 M2 Nyloc traps (inside 4.04 mm solid floor!) + Prusa bridges!
    pol_hole_y = P["pololu_y_min_mm"] + P["pololu_hole_inset_mm"]
    pol_hole_xs = (
        P["pololu_x_min_mm"] + P["pololu_hole_inset_mm"],
        P["pololu_x_min_mm"] + P["pololu_hole_inset_mm"] + P["pololu_hole_pitch_mm"],
    )
    pololu_nyloc_cutters = []
    for px_h in pol_hole_xs:
        pololu_nyloc_cutters.extend(
            _make_vertical_prusa_nyloc_cutters(
                px_h, pol_hole_y, z0, P["pololu_nut_seat_z_mm"], z_flr + P["pololu_boss_h_mm"],
                P["m2_nyloc_af_mm"], P["m2_clear_dia_mm"], P["layer_h_mm"],
            )
        )

    # Generate uniform hex-isogrid cutouts across ALL open floor zones of the Honeycomb Shell!
    af = P["shell_hex_af_mm"]
    web = P["shell_hex_web_mm"]
    r_ac = af / math.sqrt(3.0)
    r_flat = af / 2.0
    taper_dx = xt1 - xt0
    taper_dy = yf - ym
    taper_len = math.hypot(taper_dx, taper_dy)

    def _keep_shell_hex(cx: float, cy: float) -> bool:
        # Check EVERY vertex of the 6-sided hexagon against ALL straight + slanted taper outer edges!
        for vx, vy in _hex_pts(cx, cy, af, 0.0):
            if vx < x0 + rt_rear + 3.0 or vx > x1 - 4.0:
                return False
            if vy > (ym - rt_pos) - 2.8 or vy < -(ym - rt_neg) + 2.8:
                return False
            d_taper = ((vx - xt0) * taper_dy + (abs(vy) - ym) * (-taper_dx)) / taper_len
            if d_taper < 3.2:
                return False

        # Keep clear of all 6 symmetric M3 deck mounting holes
        for bx, by in all_deck_bolts:
            if math.hypot(cx - bx, cy - by) < r_ac + 5.8:
                return False

        # Keep >= 2.4 mm solid floor around all 4 Pi 5 Ø10.00 mm M2.5 Nyloc boss base collars!
        for px in pi_xs:
            for py in pi_ys:
                if math.hypot(cx - px, cy - py) < r_ac + (P["pi_boss_base_od_mm"] / 2.0 + 2.4):
                    return False

        # Battery Velcro strap slots & cradle walls (X = 22.4..172.92, Y = -7.73..+63.0)
        for sx in P["batt_strap_xs_mm"]:
            for sy in P["batt_strap_ys_mm"]:
                if abs(cx - sx) < 10.0 + r_ac + 2.4 and abs(cy - sy) < 1.9 + r_flat + 2.4:
                    return False
        # Battery -Y divider wall
        if (22.4 - r_ac - 2.2) < cx < (172.92 + r_ac + 2.2) and (-7.73 - r_flat - 2.2) < cy < (-5.13 + r_flat + 2.2):
            return False
        # Battery rear & front short-side corner L-retainers
        for xw0, xw1 in ((22.4, 25.0), (170.32, 172.92)):
            if (xw0 - r_ac - 2.2) < cx < (xw1 + r_ac + 2.2) and (
                (-7.73 - r_flat - 2.2) < cy < (P["batt_port_y_min_mm"] + r_flat + 2.2)
                or (P["batt_port_y_max_mm"] - r_flat - 2.2) < cy < (63.0 + r_flat + 2.2)
            ):
                return False
        # Battery +Y corner retention tabs (X = 22.4..38.0 & 152.0..172.92, Y = +63..+70)
        for tx0, tx1 in ((22.4, 38.0), (152.0, 172.92)):
            if (tx0 - r_ac - 2.2) < cx < (tx1 + r_ac + 2.2) and cy > 63.0 - r_flat - 2.2:
                return False

        # Pololu #2806 M2 Nyloc bosses & pin-relief cutout (X = 24.5..51.5, Y = -66.5..-40.0)
        if (24.5 - r_ac - 2.2) < cx < (51.5 + r_ac + 2.2) and cy < -40.0 + r_flat + 2.2:
            return False

        # Rear & Mid outboard wire drop chutes
        for dx0, dx1, dy0, dy1 in (
            (P["rear_drop_x0_mm"], P["rear_drop_x1_mm"], P["rear_drop_y0_mm"], P["rear_drop_y1_mm"]),
            (P["mid_drop_x0_mm"], P["mid_drop_x1_mm"], P["mid_drop_y0_mm"], P["mid_drop_y1_mm"]),
        ):
            if (dx0 - r_ac - 2.4) < cx < (dx1 + r_ac + 2.4) and (dy0 - r_flat - 2.4) < cy < (dy1 + r_flat + 2.4):
                return False

        # Hobbywing RPM bay & zip-tie slots (X = 24..50, Y = -35..-18)
        if (24.0 - r_ac - 2.0) < cx < (50.0 + r_ac + 2.0) and (-35.0 - r_flat - 2.0) < cy < (-18.0 + r_flat + 2.0):
            return False

        # FS-iA10B walls (X = 74.1..130.0, Y = -66.5..-29.6; keep floor solid beneath all walls!)
        if (74.1 - r_ac - 2.0) < cx < (76.5 + r_ac + 2.0) and cy < (-29.6 + r_flat + 2.0):
            return False
        if (74.1 - r_ac - 2.0) < cx < (130.0 + r_ac + 2.0) and (-32.0 - r_flat - 2.0) < cy < (-29.6 + r_flat + 2.0):
            return False
        if (127.6 - r_ac - 2.0) < cx < (130.0 + r_ac + 2.0) and cy < (-29.6 + r_flat + 2.0):
            return False

        return True

    shell_hex_centers = _generate_hex_centers(x0 + rt_rear, x1 - 4.0, -ym + rt_neg, ym - rt_pos, af, web, _keep_shell_hex)

    with BuildPart() as bp:
        # 1. Stiffened 4.00 mm Structural Deck Slab (Z = 14.20 .. 18.20 mm)
        with BuildSketch(Plane.XY.offset(z0)):
            with BuildLine():
                Polyline(*_shell_outer_profile_pts(), close=True)
            make_face()
        extrude(amount=t_flr)

        # 2. Monolithic Zero-Seam U-Shaped Perimeter Stiffening Rim (Rear + -Y + +Y, flush ahead of X=229!)
        with BuildPart(mode=Mode.PRIVATE) as bp_rim:
            with BuildSketch(Plane.XY.offset(z_flr - 1.0)):
                with BuildLine():
                    Polyline(*_shell_outer_profile_pts(), close=True)
                make_face()
            extrude(amount=rh + 1.0)
            with BuildSketch(Plane.XY.offset(z_flr - 2.0)):
                with BuildLine():
                    Polyline(
                        (x0 + rt_rear, -(ym - rt_neg)), (x1 + 2.0, -(ym - rt_neg)),
                        (x1 + 2.0, ym - rt_pos), (x0 + rt_rear, ym - rt_pos), close=True,
                    )
                make_face()
            extrude(amount=rh + 4.0, mode=Mode.SUBTRACT)
            # Clear front neck (X > 229.0) cleanly via 45 deg ramp down to flush Z = 18.20 mm!
            with BuildSketch(Plane.XZ):
                with BuildLine():
                    Polyline(
                        (229.0 - rh, z_flr + rh + 1.0), (x1 + 2.0, z_flr + rh + 1.0),
                        (x1 + 2.0, z_flr - 2.0), (229.0 + 2.0, z_flr - 2.0),
                        (229.0, z_flr), close=True,
                    )
                make_face()
            extrude(amount=ym + 2.0, both=True, mode=Mode.SUBTRACT)
            # Step -Y rim down cleanly to Z = 21.20 mm across Pi 5 (X = 139.4 .. 229.0 -> 3.40 mm below PCB!)
            with BuildSketch(Plane.XZ.offset(ym - 2.0)):
                with BuildLine():
                    Polyline(
                        (136.0, z_flr + rh + 1.0),
                        (231.0, z_flr + rh + 1.0),
                        (231.0, z_flr + rh_pi),
                        (136.0 + (rh - rh_pi), z_flr + rh_pi),
                        close=True,
                    )
                make_face()
            extrude(amount=rt_neg + 4.0, both=True, mode=Mode.SUBTRACT)
        add(bp_rim.part)

        # 3. User-Owned 144.32 x 67.13 mm Battery Pack Open-Top 4-Corner Cradle (+Y: X = 25.0..170.32, Y = -5.13..+63.0)
        bw = P["batt_wall_t_mm"]
        bh = P["batt_wall_h_mm"]
        bx0, bx1 = P["batt_x_min_mm"], P["batt_x_max_mm"]
        by0, by1 = P["batt_y_min_mm"], P["batt_y_max_mm"]
        # Continuous 12.0 mm tall -Y divider wall
        with Locations((0.5 * ((bx0 - bw) + (bx1 + bw)), by0 - bw, z_flr - 1.0)):
            Box((bx1 + bw) - (bx0 - bw), bw, bh + 1.0, align=(Align.CENTER, Align.MIN, Align.MIN))
        # BOTH short-side corner L-retainers leaving 48.0 mm wide open central port windows (Y = +5.0..+53.0)!
        for xw in (bx0 - bw, bx1):
            for sy0, sy1 in ((by0 - bw, P["batt_port_y_min_mm"]), (P["batt_port_y_max_mm"], by1)):
                with Locations((xw, 0.5 * (sy0 + sy1), z_flr - 1.0)):
                    Box(bw, sy1 - sy0, bh + 1.0, align=(Align.MIN, Align.CENTER, Align.MIN))
        # +Y corner retention tabs fusing straight into +Y outer rim (clear of Velcro straps at X = 50..70 & 117..137!)
        for tx0, tx1 in ((bx0 - bw, 38.0), (152.0, bx1 + bw)):
            with Locations((0.5 * (tx0 + tx1), by1, z_flr - 1.0)):
                Box(tx1 - tx0, ym - by1, bh + 1.0, align=(Align.CENTER, Align.MIN, Align.MIN))

        # 4. Pololu #2806 (rcm01b): 2x Integral Ø4.80 mm x 3.36 mm M2 Standoff Bosses on exact 19.05 mm pitch!
        #    No tight perimeter walls (zero risk of touching edge solder fillets); 3.36 mm boss + open pin-relief bay
        #    clears all 39 underside 2.0 mm header solder pins by >= +1.36 mm (+5.40 mm over central cutout)!
        px0 = P["pololu_x_min_mm"]
        px1 = px0 + P["pololu_size_mm"]
        py0 = P["pololu_y_min_mm"]
        py1 = py0 + P["pololu_size_mm"]
        for px_h in pol_hole_xs:
            with Locations((px_h, pol_hole_y, z_flr - 1.0)):
                Cylinder(radius=P["pololu_boss_od_mm"] / 2.0, height=P["pololu_boss_h_mm"] + 1.0,
                         align=(Align.CENTER, Align.CENTER, Align.MIN))

        # 5. Hobbywing RPM Sensor (86060041) Split-Tab Bay (X = 25.0..49.0, Y = -31.5..-20.7 over open plenum!)
        rx0 = P["rpm_x_min_mm"]
        rx1 = rx0 + P["rpm_len_mm"]
        ry0 = P["rpm_y_min_mm"]
        ry1 = ry0 + P["rpm_wid_mm"]
        rw_rpm = P["rpm_wall_t_mm"]
        rh_rpm = P["rpm_wall_h_mm"]
        for sx0, sx1 in ((rx0, rx0 + 7.5), (rx1 - 7.5, rx1)):
            for wy in (ry0 - rw_rpm, ry1):
                with Locations((0.5 * (sx0 + sx1), wy, z_flr - 1.0)):
                    Box(sx1 - sx0, rw_rpm, rh_rpm + 1.0, align=(Align.CENTER, Align.MIN, Align.MIN))

        # 6. FlySky FS-iA10B Receiver Cradle (Mid -Y: 51.10 x 34.50 mm snug anti-rattle cavity for 50.60 x 34.00 unit!)
        #    PWM headers face REARWARD (-X) toward Pololu; dual antennas exit FORWARD (+X) w/ 3-point stops & NO forks!
        fx0 = P["rx_x_min_mm"]
        fx1 = fx0 + P["rx_len_mm"]
        fy0 = P["rx_y_min_mm"]
        fy1 = fy0 + P["rx_wid_mm"]
        fw = P["rx_wall_t_mm"]
        fh = P["rx_wall_h_mm"]
        # Rear (-X, PWM header end): narrow extreme-corner cheeks (31.10 mm clear PWM window) + 1.44 mm low bottom curb!
        for ny0, ny1 in ((-67.5, -64.8), (-33.7, fy1 + fw)):
            with Locations((fx0 - fw, 0.5 * (ny0 + ny1), z_flr - 1.0)):
                Box(fw, ny1 - ny0, fh + 1.0, align=(Align.MIN, Align.CENTER, Align.MIN))
        with Locations((fx0 - fw, 0.5 * (fy0 + fy1), z_flr - 1.0)):
            Box(fw, fy1 - fy0, P["rx_rear_curb_h_mm"] + 1.0, align=(Align.MIN, Align.CENTER, Align.MIN))
        # Continuous +Y side wall (ends at fx1=127.60; X=127.6..130.0 steps cleanly to 3.60 mm below Pi 5 microSD zone!)
        with Locations((0.5 * ((fx0 - fw) + fx1), fy1, z_flr - 1.0)):
            Box(fx1 - (fx0 - fw), fw, fh + 1.0, align=(Align.CENTER, Align.MIN, Align.MIN))
        # Forward (+X, antenna end, Z_top = 21.88 < Pi 5 microSD finger zone):
        # 3 solid anti-rattle stops (both outer corners + very middle center stop) leaving TWO 9.0 mm wide open antenna gaps!
        fh_f = P["rx_front_stop_h_mm"]
        for sy0, sy1 in ((-67.5, -61.5), (-52.5, -46.0), (-37.0, fy1 + fw)):
            with Locations((fx1, 0.5 * (sy0 + sy1), z_flr - 1.0)):
                Box(fw, sy1 - sy0, fh_f + 1.0, align=(Align.MIN, Align.CENTER, Align.MIN))

        # 7. Raspberry Pi 5: 4x Integral Flush Ø7.00 mm x 6.48 mm Bosses w/ Ø10.00 mm M2.5 Nyloc Base Collars!
        r_boss = P["pi_boss_od_mm"] / 2.0        # 3.50 mm
        r_base = P["pi_boss_base_od_mm"] / 2.0   # 5.00 mm (2.00 mm corner wall on M2.5 Nyloc; 0.77 mm clear of Battery!)
        h_boss = P["pi_boss_h_mm"]               # 6.48 mm (54*0.12) -> Z_bed=10.52 N=87, PCB bottom Z = 24.76 mm
        h_collar = 1.08                          # 9*0.12 exact! Z_bed = 4.04 .. 5.12 mm (N=42; above Prusa Step 2 @ 5.00!)
        h_cone = 1.56                            # 13*0.12 exact! (43.9 deg cone Z_bed = 5.12 .. 6.68 N=55 < 21.76 SC1148 pins!)
        for bx in pi_xs:
            for by in pi_ys:
                with Locations((bx, by, z_flr - 1.0)):
                    Cylinder(radius=r_base, height=h_collar + 1.0,
                             align=(Align.CENTER, Align.CENTER, Align.MIN))
                with Locations((bx, by, z_flr + h_collar)):
                    Cone(bottom_radius=r_base, top_radius=r_boss, height=h_cone,
                         align=(Align.CENTER, Align.CENTER, Align.MIN))
                with Locations((bx, by, z_flr - 1.0)):
                    Cylinder(radius=r_boss, height=h_boss + 1.0,
                             align=(Align.CENTER, Align.CENTER, Align.MIN))

        # 8. Cut Signature Hex-Isogrid Honeycomb Lattice through Deck Floor!
        for hcx, hcy in shell_hex_centers:
            with BuildSketch(Plane.XY.offset(z0 - 1.0)):
                with BuildLine():
                    Polyline(*_hex_pts(hcx, hcy, af, rot_deg=0.0), close=True)
                make_face()
            extrude(amount=t_flr + 2.0, mode=Mode.SUBTRACT)

        # 9. Cut 4x Heavy-Duty Battery Velcro Strap Slots (100% unobstructed from below!)
        for sx in P["batt_strap_xs_mm"]:
            for sy in P["batt_strap_ys_mm"]:
                with Locations((sx, sy, z0 - 1.0)):
                    Box(P["batt_strap_len_x_mm"], P["batt_strap_w_y_mm"], t_flr + 2.0,
                        align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        # 10. Cut Unobstructed RPM Zip-Tie Slots + Rear/Mid Outboard Drop Chutes + Under-Pololu Relief
        for zy in (ry0 - 1.1, ry1 + 1.1):
            with Locations((0.5 * (rx0 + rx1), zy, z0 - 1.0)):
                Box(6.0, 2.0, t_flr + 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        for dx0, dx1, dy0, dy1, ch in (
            (P["rear_drop_x0_mm"], P["rear_drop_x1_mm"], P["rear_drop_y0_mm"], P["rear_drop_y1_mm"], 2.5),
            (P["mid_drop_x0_mm"], P["mid_drop_x1_mm"], P["mid_drop_y0_mm"], P["mid_drop_y1_mm"], 3.0),
            # Under-Pololu open solder-pin relief bay (strictly >= 2.78 mm clear of both M2 Nyloc traps @ Y=-62.7!)
            (px0 + 2.0, px1 - 2.0, -57.5, py1 - 1.5, 2.0),
        ):
            with BuildSketch(Plane.XY.offset(z0 - 1.0)):
                with BuildLine():
                    Polyline(*_chamfer_rect(dx0, dx1, dy0, dy1, ch), close=True)
                make_face()
            extrude(amount=t_flr + 2.0, mode=Mode.SUBTRACT)

        # 11. 4x Pi 5 M2.5 Nyloc Traps + 2x Pololu #2806 M2 Nyloc Traps (w/ 2-Layer 0.12 mm Prusa Bridges!)
        for pnc in pi_nyloc_cutters:
            add(pnc, mode=Mode.SUBTRACT)
        for polc in pololu_nyloc_cutters:
            add(polc, mode=Mode.SUBTRACT)

        # 12. 6x Symmetric (Y = +/-40.00) Precision ROUND Top-Access M3x18 Through-Holes (ZERO slots!)
        for bx, by in all_deck_bolts:
            with Locations((bx, by, z0 - 1.0)):
                Cylinder(radius=P["m3_clear_dia_mm"] / 2.0, height=t_flr + 3.0,
                         align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    part = bp.part
    part.label = "P4_Honeycomb_Deck"
    part.color = Color(0.16, 0.58, 0.48)
    return part


# ==============================================================================
# SOLID 3 — P4_Camera_Mount_12deg (Monolithic 1-Piece Fixed 12.0 deg Mount)
# ==============================================================================

def build_camera_mount_12deg() -> Part:
    """Build Solid 3: Monolithic 1-Piece Fixed 12.0 deg Downward Camera Mount!"""
    z0 = Z_RAIL_TOP                        # 14.20 mm
    tf = P["cam_base_flange_z_mm"]         # 4.00 mm -> base top Z = 18.20 mm
    x0 = P["cam_base_x_min_mm"]            # 288.00
    x1 = P["cam_base_x_max_mm"]            # 312.50
    yf = P["cam_base_half_y_mm"]           # 44.50
    yb_in = P["cam_buttress_y_in_mm"]      # 22.00
    yb_out = P["cam_buttress_y_out_mm"]    # 27.50
    z_top = P["cam_top_z_mm"]              # 85.00
    tilt = P["cam_tilt_deg"]               # 12.00 deg downward
    t_baf = P["cam_baffle_t_mm"]           # 4.40 mm
    xf_opt = P["cam_opt_x_front_mm"]       # 306.20
    zf_opt = Z_CAM_OPT                     # 63.20

    tan_t = math.tan(math.radians(tilt))
    cos_t = math.cos(math.radians(tilt))
    dx_slab = t_baf / cos_t

    def _x_front(z: float) -> float:
        return xf_opt + (z - zf_opt) * tan_t

    def _x_rear(z: float) -> float:
        return _x_front(z) - dx_slab

    cam_loc = Location((xf_opt, 0.0, zf_opt), (0.0, tilt, 0.0))
    tilted_cutters = []

    dp = P["cam_damper_pitch_mm"] / 2.0
    r_dmp = P["cam_damper_bore_mm"] / 2.0
    for sy in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            c_loc = _make_x_teardrop_cutter_local(sy * dp, sz * dp, -t_baf - 4.0, 4.0, r_dmp)
            tilted_cutters.append(c_loc.moved(cam_loc))

    cy_cut = P["cam_cutout_half_y_mm"]
    with BuildPart() as bp_usb_cut:
        with BuildSketch(Plane.YZ.offset(-t_baf - 4.0)):
            with BuildLine():
                Polyline(
                    (-cy_cut, -40.0), (cy_cut, -40.0),
                    (cy_cut, 0.0), (0.0, cy_cut),
                    (-cy_cut, 0.0), close=True,
                )
            make_face()
        extrude(amount=t_baf + 8.0)
    tilted_cutters.append(bp_usb_cut.part.moved(cam_loc))

    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(z0)):
            with BuildLine():
                Polyline(*_chamfer_rect(x0, x1, -yf, yf, 3.0), close=True)
            make_face()
        extrude(amount=tf)

        with BuildSketch(Plane.XY.offset(z0 - 1.0)):
            with BuildLine():
                Polyline(*_chamfer_rect(300.0, 309.0, -15.0, 15.0, 2.5), close=True)
            make_face()
        extrude(amount=tf + 2.0, mode=Mode.SUBTRACT)

        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(
                    (_x_rear(z0), z0), (_x_front(z0), z0),
                    (_x_front(z_top), z_top), (_x_rear(z_top), z_top), close=True,
                )
            make_face()
        extrude(amount=yb_in + 1.5, both=True)

        z_toe = 34.00
        pts_but = [
            (x0, z0), (x1, z0), (x1, z0 + tf),
            (_x_front(z_toe), z_toe), (_x_front(z_top), z_top),
            (_x_rear(z_top) - 2.2, z_top), (x0, z0 + tf + 3.96),
        ]
        for sy in (-1.0, 1.0):
            ym_but = sy * 0.5 * (yb_in + yb_out)
            with BuildSketch(Plane.XZ.offset(-ym_but)):
                with BuildLine():
                    Polyline(*pts_but, close=True)
                make_face()
            extrude(amount=0.5 * (yb_out - yb_in), both=True)

        y_arch = 19.50
        z_arch_leg = z0 + tf + 2.04
        z_arch_apex = z_arch_leg + y_arch / math.tan(math.radians(44.0))
        with BuildSketch(Plane.YZ.offset(x0 - 2.0)):
            with BuildLine():
                Polyline(
                    (-y_arch, z0 + tf), (y_arch, z0 + tf),
                    (y_arch, z_arch_leg), (0.0, z_arch_apex), (-y_arch, z_arch_leg), close=True,
                )
            make_face()
        extrude(amount=(x1 - x0) + 4.0, mode=Mode.SUBTRACT)

        for sy in (-1.0, 1.0):
            pts_tc = [
                (sy * (yb_out - 3.96), z_top + 1.0), (sy * (yb_out + 1.0), z_top + 1.0),
                (sy * (yb_out + 1.0), z_top - 3.96), (sy * yb_out, z_top - 3.96),
                (sy * (yb_out - 3.96), z_top),
            ]
            if sy < 0:
                pts_tc = list(reversed(pts_tc))
            with BuildSketch(Plane.YZ.offset(x0 - 2.0)):
                with BuildLine():
                    Polyline(*pts_tc, close=True)
                make_face()
            extrude(amount=(x1 - x0) + 4.0, mode=Mode.SUBTRACT)

        for tc in tilted_cutters:
            add(tc, mode=Mode.SUBTRACT)

        for bx in P["cam_bolt_xs_mm"]:
            for sy in (-1.0, 1.0):
                with Locations((bx, sy * P["cam_bolt_y_mm"], z0 - 1.0)):
                    Cylinder(radius=P["m3_clear_dia_mm"] / 2.0, height=tf + 3.0,
                             align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    part = bp.part
    part.label = "P4_Camera_Mount_12deg"
    part.color = Color(0.86, 0.34, 0.20)
    return part


# ==============================================================================
# Full 4-Solid Top-Deck Assembly (RigidJoint-Mated, Zero Overlap, Zero Floating!)
# ==============================================================================

def build_deck_assembly() -> Compound:
    """Build complete 4-solid Prototype 4 Hybrid Top-Deck assembly on datum Z = 0.000 mm."""
    rear_rail = build_rear_rail()
    front_rail = build_front_rail()
    shell = build_honeycomb_deck()
    cam_mount = build_camera_mount_12deg()

    RigidJoint(label="rail_splice_rear", to_part=rear_rail,
               joint_location=Location((P["rear_rail_x_max_mm"], 0.0, 0.0)))
    RigidJoint(label="rail_splice_front", to_part=front_rail,
               joint_location=Location((P["rear_rail_x_max_mm"], 0.0, 0.0)))
    rear_rail.joints["rail_splice_rear"].connect_to(front_rail.joints["rail_splice_front"])

    RigidJoint(label="shell_seat_rail", to_part=rear_rail,
               joint_location=Location((19.0, 0.0, Z_RAIL_TOP)))
    RigidJoint(label="shell_mount", to_part=shell,
               joint_location=Location((19.0, 0.0, Z_RAIL_TOP)))
    rear_rail.joints["shell_seat_rail"].connect_to(shell.joints["shell_mount"])

    RigidJoint(label="cam_seat_front", to_part=front_rail,
               joint_location=Location((300.25, 0.0, Z_RAIL_TOP)))
    RigidJoint(label="cam_mount_base", to_part=cam_mount,
               joint_location=Location((300.25, 0.0, Z_RAIL_TOP)))
    front_rail.joints["cam_seat_front"].connect_to(cam_mount.joints["cam_mount_base"])

    return Compound(
        label="Prototype4_Hybrid_Honeycomb_Locknut_Deck",
        children=[rear_rail, front_rail, shell, cam_mount],
    )


# ==============================================================================
# Parametric Metrology, Locknut Stack-Up, Keep-Out, FOV & Pure-Analytic Assertions
# ==============================================================================

def run_metrology_assertions(assy: Compound):
    solids = assy.solids()
    assert len(solids) == 4, f"Expected 4 printable solids, got {len(solids)}"
    rear_r, front_r, shell_s, cam_s = solids

    bb_all = assy.bounding_box()
    bb_rr = rear_r.bounding_box()
    bb_fr = front_r.bounding_box()
    bb_sh = shell_s.bounding_box()
    bb_cm = cam_s.bounding_box()

    # 1. Shared Deck Underside Datum Z = 0.000 mm (ZERO downward intrusion into +Y LiPo tray!)
    assert abs(bb_all.min.Z - 0.0) < 1e-4
    assert abs(bb_rr.min.Z - 0.0) < 1e-4
    assert abs(bb_fr.min.Z - 0.0) < 1e-4
    assert abs(bb_sh.min.Z - Z_RAIL_TOP) < 1e-4
    assert abs(bb_cm.min.Z - Z_RAIL_TOP) < 1e-4

    # 2. Overall span, 121 mm overlap, 100% symmetric 90 mm rails & Bambu P2S bounds!
    assert abs(bb_rr.min.X - (-7.80)) < 1e-3
    assert abs(bb_fr.max.X - 332.20) < 1e-3
    assert abs((bb_fr.max.X - bb_rr.min.X) - 340.00) < 1e-3
    assert abs(bb_rr.size.Y - 90.00) < 1e-2
    assert abs(bb_fr.size.Y - 90.00) < 1e-2
    overlap_len = P["rear_rail_x_max_mm"] - P["front_rail_x_min_mm"]
    assert 110.0 <= overlap_len <= 135.0
    for lbl, bb in [("RearRail", bb_rr), ("FrontRail", bb_fr), ("HoneycombDeck", bb_sh), ("CamMount", bb_cm)]:
        assert max(bb.size.X, bb.size.Y, bb.size.Z) <= 240.0, f"{lbl} exceeds P2S limit: {bb.size}"

    # 3. Width compliance (M6a <= 140.5 mm; M8 front neck <= 90 mm across X >= 240 mm)
    assert bb_all.size.Y <= 140.0 + 1e-3
    assert P["shell_taper_x_end_mm"] <= 240.0 + 1e-6
    assert 2.0 * P["shell_front_half_y_mm"] <= 90.0 + 1e-6

    # 4. Captive DIN 985 Nyloc Locknut Stack-Up, Wall Margins & Zero-Protrusion Verification!
    # 4a. Joint A: 8x Horizontal Splice (M3x20 SHCS + 0.50 washer -> 4.00 mm Front wall + M3 Nyloc)
    rear_beam_t = P["rail_outer_half_y_mm"] - P["rear_beam_in_y_mm"]  # 10.00 mm
    splice_stack = 0.50 + rear_beam_t + P["splice_lat_clear_mm"] + P["splice_front_wall_mm"]  # 14.65 mm
    splice_protrusion = 20.00 - splice_stack  # 5.35 mm (> 4.00 Nyloc -> +1.35 mm = 2.7 threads!)
    assert splice_protrusion >= 5.00
    y_nut_seat = P["front_beam_out_y_mm"] - P["splice_front_wall_mm"]  # 30.85 mm
    assert y_nut_seat - splice_protrusion >= P["front_beam_in_y_mm"] + 2.00
    r_ac_m3 = P["m3_nyloc_af_mm"] / math.sqrt(3.0)
    z_trap_peak = (P["splice_bolt_z_mm"] + r_ac_m3 / 2.0) + (P["m3_nyloc_af_mm"] / 2.0) / math.tan(math.radians(P["splice_roof_deg"]))
    assert Z_RAIL_TOP - z_trap_peak >= 1.85
    assert (P["splice_bolt_z_mm"] - r_ac_m3) >= P["rail_floor_mm"] + 0.25
    # Verify every horizontal splice bolt stays >= 14.5 mm c-to-c from every vertical deck locknut!
    for sx in P["splice_bolt_xs_mm"]:
        for dx, _ in P["shell_rear_bolts_xy"]:
            assert abs(sx - dx) >= 14.5, f"Splice X={sx} too close to vertical deck locknut X={dx}!"

    # 4b. Joint B & C: 6x Quick-Release Deck & 4x Camera Mount (M3x18 SHCS + 0.50 washer -> underside M3 Nyloc)
    rail_comp_h = Z_RAIL_TOP - P["rail_nut_seat_z_mm"]  # 8.28 mm
    vert_m3_stack = 0.50 + P["shell_floor_mm"] + rail_comp_h  # 12.82 mm
    vert_m3_prot = 18.00 - vert_m3_stack  # 5.18 mm (+1.18 mm = 2.36 threads past nylon ring!)
    assert vert_m3_prot >= 5.00
    assert P["rail_nut_seat_z_mm"] - vert_m3_prot >= 0.70
    assert (rear_beam_t - P["m3_nyloc_af_mm"]) / 2.0 >= 2.15 - 1e-6

    # 4c. Joint E: 4x Pi 5 Standoff Bosses (M2.5x12 SHCS + 0.50 washer -> underside M2.5 Nyloc)
    pi_boss_comp = (Z_DECK_TOP + P["pi_boss_h_mm"]) - P["pi_nut_seat_z_mm"]  # 5.76 mm
    pi_stack = 1.60 + 0.50 + pi_boss_comp  # 7.86 mm
    pi_prot = 12.00 - pi_stack  # 4.14 mm (+0.64 mm = 1.42 threads past M2.5 Nyloc!)
    assert pi_prot >= 4.00
    assert (P["pi_nut_seat_z_mm"] - pi_prot) - Z_RAIL_TOP >= 0.55
    assert (P["pi_boss_base_od_mm"] / 2.0) - (P["m25_nyloc_af_mm"] / math.sqrt(3.0)) >= 1.95

    # 4d. Joint F: 2x Pololu #2806 M2 Standoff Bosses (M2x8 SHCS -> underside captive M2 Nyloc in solid floor)
    pol_boss_comp = (Z_DECK_TOP + P["pololu_boss_h_mm"]) - P["pololu_nut_seat_z_mm"]  # 3.60 mm
    pol_stack = 1.02 + pol_boss_comp  # 4.62 mm (1.02 mm Pololu rcm01b PCB + 3.60 mm PETG)
    pol_prot = 8.00 - pol_stack  # 3.38 mm (+0.38..0.68 mm past 2.70-3.00 mm DIN 985 M2 Nyloc!)
    assert pol_prot >= 3.25
    assert (P["pololu_nut_seat_z_mm"] - pol_prot) - Z_RAIL_TOP >= 0.35
    assert P["pololu_boss_h_mm"] >= 3.20  # >= +1.20 mm clear above 2.0 mm underside solder pins!
    assert (P["pololu_boss_od_mm"] - P["m2_clear_dia_mm"]) / 2.0 >= 1.24  # >= 1.20 mm FDM min-wall!

    # 5. Tower Bolts Stack-Up (Rear #9039 & Front #9038 brass inserts, tip Z = -7.82 mm!)
    tip_z = -(12.0 - P["tower_pad_thick_mm"] - 0.50)  # -7.82 mm
    assert -tip_z - 4.48 >= 3.30 and 8.48 - (-tip_z) >= 0.60
    assert -tip_z - 3.56 >= 4.20 and 9.56 - (-tip_z) >= 1.70

    # 6. Exact Bambu Lab P2S 0.20 mm Initial / 0.12 mm Layer Grid Audit on 100% of Horizontal Planar Faces!
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_BSplineSurface, GeomAbs_Plane
    from OCP.TopExp import TopExp
    from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    h0 = P["initial_layer_h_mm"]
    lh = P["layer_h_mm"]
    for s in solids:
        z_min_s = s.bounding_box().min.Z
        for f in s.faces():
            surf = BRepAdaptor_Surface(f.wrapped)
            if surf.GetType() == GeomAbs_Plane:
                pln = surf.Plane()
                n_dir = pln.Axis().Direction()
                if abs(n_dir.Z()) > 0.9999:
                    z_bed = pln.Location().Z() - z_min_s
                    if abs(z_bed) > 1e-4:
                        k = (z_bed - h0) / lh
                        assert z_bed >= h0 - 1e-4 and abs(k - round(k)) < 1e-3, (
                            f"{s.label} horizontal face at Z_bed={z_bed:.4f} mm is NOT on {h0}+{lh}*k grid (k={k:.4f})!"
                        )

    # 7. User Battery Pack (144.32 x 67.13 mm) & Pi 5 Packaging Assertions
    assert (P["batt_x_max_mm"] - P["batt_x_min_mm"]) >= 144.32 + 0.9
    assert (P["batt_y_max_mm"] - P["batt_y_min_mm"]) >= 67.13 + 0.9
    assert (P["batt_y_min_mm"] - P["batt_wall_t_mm"]) - P["pi_y_max_mm"] >= 2.00  # Battery divider clears Pi 5!
    assert P["pi_boss_h_mm"] >= 6.00
    assert P["pi_boss_od_mm"] <= 2.0 * P["pi_hole_offset_mm"] + 1e-6
    assert (Z_DECK_TOP + P["pi_boss_h_mm"]) - (Z_DECK_TOP + P["shell_pi_rim_h_mm"]) >= 3.00
    assert P["cam_base_x_min_mm"] - P["pi_x_max_mm"] >= 55.0

    # 8. Camera Optical Axis Sign Check (12.0 deg DOWNWARD!) & Lower -53 deg VFOV Ray Margin
    cam_loc = Location((P["cam_opt_x_front_mm"], 0.0, Z_CAM_OPT), (0.0, P["cam_tilt_deg"], 0.0))
    p0 = cam_loc.position
    p1 = (cam_loc * Location((10.0, 0.0, 0.0))).position
    opt_dir = (p1 - p0).normalized()
    assert opt_dir.X > 0.97 and opt_dir.Z < -0.20
    pcb_front = p0 + opt_dir * 8.2
    z_ray_nose = pcb_front.Z - (P["deck_x_max_mm"] - pcb_front.X) * math.tan(math.radians(53.0))
    assert z_ray_nose > P["tower_pad_thick_mm"] + 25.0

    # 9. 100% Pure Analytic B-Rep Check (ZERO BSpline surfaces, ZERO open B-Rep edges!)
    bsplines = 0
    open_edges = 0
    for s in solids:
        for f in s.faces():
            if BRepAdaptor_Surface(f.wrapped).GetType() == GeomAbs_BSplineSurface:
                bsplines += 1
        ef_map = TopTools_IndexedDataMapOfShapeListOfShape()
        TopExp.MapShapesAndAncestors_s(s.wrapped, TopAbs_EDGE, TopAbs_FACE, ef_map)
        for idx in range(1, ef_map.Extent() + 1):
            if ef_map.FindFromIndex(idx).Extent() < 2:
                open_edges += 1
    assert bsplines == 0, f"Found {bsplines} BSpline surfaces!"
    assert open_edges == 0, f"Found {open_edges} open B-Rep edges!"


assembly = build_deck_assembly()
run_metrology_assertions(assembly)
result = assembly
