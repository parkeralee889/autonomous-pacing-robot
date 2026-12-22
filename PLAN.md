# Autonomous Track & Field Pacing Robot — Project Plan

> Local working blueprint for building and validating an autonomous 400 m track pacing robot.

## 1. Project Overview & Goals
- **Objective:** Build an autonomous ground vehicle that paces runners around a standard 400 m oval track at a programmed workout pace (**4:00–8:00/mile**, ~**7.5–15 mph / 3.35–6.7 m/s**).
- **Power Headroom:** Design drivetrain and gearing for **20+ mph** top speed so sustained pacing at 10–15 mph runs at ~35–50% power, preventing thermal throttling over multi-mile sessions.
- **Core Technical Goal:** Feature a custom real-world **Machine Learning** perception model benchmarked against a classical OpenCV baseline.
- **Timeline & Budget:** **2–4 months**; **~$650–$700** target hardware spend (lenient on 3D-printing filament and spare R&D parts).
- **Available Resources:** Desktop PC with **NVIDIA RTX 3070 (8 GB VRAM)** for local ML training/auto-labeling, 3D printer + CAD workflow, and regular access to a 400 m track for real-world data collection and testing.

---

## 2. Mechanical & Chassis Plan
- **Hybrid Build Approach:** Start from a factory-assembled 1/10-scale RC chassis (keeping factory oil-filled shocks, steering linkage, axles, and differentials intact) and 3D-print only the upper mounting deck, anti-vibration camera mount, and electronics mounts/enclosures (see [cad_reference_models.md](./cad_reference_models.md)).
- **Locked-In Base Vehicle ([car_mechanical_bom.md](./car_mechanical_bom.md), ~$399.94 core subtotal):**
  - **Traxxas Ford Fiesta ST Rally BL-2s AWD (`#74154-4`, $329.95):** Pre-assembled 1/10 AWD platform built on the Traxxas **`#7422` Low-CG (LCG) chassis tub** with factory **Extreme Heavy Duty (EHD) suspension (`#9038`/`#9039` shock towers)**, long-travel oil-filled Ultra Shocks, **21 mm ground clearance** (safe for outdoor track debris), clipless rally body, `165 × 50 × 23/26 mm` battery bay, BL-2s 3300 KV brushless motor, and separate waterproof ESC & receiver.
  - **Battery & Charging (`~$65` for 2 packs):** **Ovonic 2S 7200 mAh 130C hard-case LiPo two-pack (`B0D95KXNSJ`, XT60 + included XT60→TRX adapters)** (~30–40 min / ~6–8 miles per pack at 12 mph; ~60–80 min across both packs). Uses existing **SkyRC e3** 2S/3S JST-XH balance charger, **LiPo fireproof safety bag**, and user-owned **XT60 male** connectors (test with included adapters during Traxxas's 30-day ESC warranty before soldering XT60 directly onto the ESC).
- **Suspension & Vibration Isolation:** Run **100% stock** Fiesta long-travel oil Ultra Shocks + included snap-on preload spacer clips (no aftermarket springs or shock oil needed for the ~500 g v1 autonomy stack), and isolate the forward camera with M2 × 6.6 mm silicone FPV anti-vibration dampers.

---

## 3. Compute, Electronics & Safety
*(Core electronics subtotal: **$292.33** · Combined v1 total: **~$692.27** — see [electronics_bom.md](./electronics_bom.md).)*
- **Main Compute:** **Raspberry Pi 5 (2 GB)** + Official Active Cooler (`SC1148`) + SanDisk Extreme 64 GB microSD, running **CPU-only ONNX Runtime / NCNN for v1** (<650 MB RAM used at 60 FPS) **and handling all v1 steering/ESC hardware PWM and Hobbywing RPM GPIO interrupts directly in Python** (single-board v1; PCIe slot remains open for an optional AI HAT+ in v2/v3).
- **Phone Control (v1 & Optional v2):** Built-in Pi 5 Wi-Fi hotspot + phone web UI for v1. The **Seeed Studio XIAO ESP32-S3 + Wio-SX1262 LoRa Kit (`102010611`)** is deferred to v2 optional upgrades solely as a plug-in USB long-range phone radio bridge (all v1 car wiring stays on the Pi 5).
- **Hardware Safety Override:** Existing **RadioMaster TX16S (4-in-1 `MULTI`)** + **FlySky FS-iA10B** 10-ch PWM receiver + **Pololu 4-Channel RC Servo Multiplexer (`#2806`, assembled)** so flipping one switch hands steering & throttle back to manual control in milliseconds even if onboard software hangs.
- **Power Isolation:** Dedicated **Anker Zolo 10K (`A1688`, 5 V / 3 A USB-C)** power bank powering the Pi 5 and camera—electrically isolating compute from motor voltage sags without soldering (optional single-battery Pololu `D24V50F5` regulator noted in [electronics_bom.md](./electronics_bom.md)).
- **Sensors:**
  - **Camera:** **ELP AR0234 (`ELP-USBGS1200P01-H110`, `B0C3C5P44Y`) 2 MP 90 FPS USB RGB Global-Shutter Camera** (110°/112° no-distortion M12 lens; Official Raspberry Pi Global Shutter IMX296 + 6 mm CS lens noted as CSI fallback in [electronics_bom.md](./electronics_bom.md)).
  - **Speed:** **Hobbywing brushless RPM sensor (`86060041`)** on motor phases wired directly to a Pi 5 3.3 V GPIO pin (no wheel magnets required).

---

## 4. Machine Learning & Vision Methodology
- **Phased ML Roadmap:**
  - **v1 (Core POC):** Modular **Vision Lane-Perception CNN + Pure Pursuit Geometric Steering** (`RGB Frame -> Left/Right Lane Lines -> Pure Pursuit -> Servo Angle`), benchmarked against a classical OpenCV lane-detection baseline.
  - **v2 (Post-POC Safety):** Lightweight obstacle/person/hurdle detection (`YOLOv8n` / `YOLO11n`) on the forward camera for automatic safety braking.
  - **v3 (Stretch Goal):** Rear-facing camera runner tracking and automated split analytics ("Smart Rabbit").
- **Why Modular Vision + Pure Pursuit:** Avoids sim-to-real oscillation at 15 mph and human RC thumb jitter from end-to-end behavioral cloning, scales cleanly across 4–18+ mph via speed-adjusted lookahead without retraining, enables visual line-overlay debugging, and natively supports future line-offset riding.
- **Model & Capture Specs:** Compact CNN (~1M–5M parameters, e.g., MobileNetV3-Small keypoint/row-anchor net) taking **RGB** input cropped (~top 35% sky/bleachers removed) and downscaled to **`320x180`**, targeting **60 FPS live** on the Pi 5 CPU.
- **Dataset & Active Learning Pipeline (RTX 3070):**
  - Collect video at **2–4 mph** (plus ~10–20% at 10–15 mph for real suspension vibration) while intentionally weaving gently to capture off-center recovery angles; sample training frames at **~2–3 FPS** to avoid near-duplicate frames.
  - Bootstrap via **Active Learning**: manually label ~100–150 starter frames (CVAT / Roboflow) -> train v0 on the RTX 3070 -> auto-label ~1,000+ frames using v0 or **SAM 2** -> manually fix only the tricky shadow/glare frames.
  - Apply heavy training augmentations (synthetic shadows, glare/brightness, track hue shifts, horizontal flips, slight tilts) to generalize across weather and track surfaces.

---

## 5. Pacing & Lane Following (v1 — Lane 1 First)
- **Lane Following (v1 — Innermost Lane 1):** Start on the innermost lane (**Lane 1**, exact 400 m) so the robot runs at one constant target speed all the way around the oval—no dynamic curve speed-ups needed for the first working prototype. The robot is placed manually in Lane 1 and stays centered between the lane lines.
- **Constant-Speed Pacing (v1):** Hold the programmed target pace using closed-loop **Hobbywing motor RPM** speed feedback calibrated against a stopwatch over a measured 400 m lap.

---

## 6. Build Roadmap & Milestones
- [ ] **Phase 1 — Hardware BOM & Repo/Doc Setup:** Finalize mechanical + electronics BOM, initialize Git repository (`.gitignore`, public `README.md`), and sync `PLAN.md` to the 3-tab Google Doc.
- [ ] **Phase 2 — Mechanical Integration & Manual RC Bring-Up:** CAD/3D-print top deck, camera mount, and enclosures; wire power, Pi 5 PWM/RPM GPIO, and RC override mux; verify fail-safe takeover on a track.
- [ ] **Phase 3 — Track Data Collection & OpenCV Baseline:** Record multi-condition track footage, implement Pure Pursuit steering, and build a classical OpenCV lane-following baseline.
- [ ] **Phase 4 — Custom ML Lane Model:** Run the RTX 3070 active-learning pipeline, export to ONNX/NCNN at 60 FPS on Pi 5 CPU, and benchmark accuracy/stability against OpenCV.
- [ ] **Phase 5 — Closed-Loop Pacing & Lap Accuracy:** Integrate closed-loop motor RPM speed control in Lane 1 and validate 400 m–3,200 m split accuracy with a runner.
- [ ] **Phase 6 — Post-POC Extensions (v2+):** Add forward obstacle safety braking, selectable line-offset riding, multi-lane pacing, optional **XIAO ESP32-S3 + Wio-SX1262** USB LoRa long-range phone bridge, and optional rear runner tracking.

---

## 7. Open Decisions Before Ordering
- **Small Fasteners Check:** Confirm you have **M2** screws/nuts/washers (camera + M2 × 6.6 mm dampers) and **4× M2.5** screws/standoffs (Raspberry Pi 5) on hand alongside your existing M3 hardware.
- **Layout Diagrams:** Update or replace the 3 legacy 4-Tec diagrams in `docs/` (`mount_overview_layout.jpg`, `4tec_mount_connection_exploded.jpg`, `4tec_topdown_mount_overlay.jpg`) for the Fiesta ST Rally (`74154-4`).
- **Repo & Docs Sync:** Initialize `.gitignore` + portfolio `README.md` and create/sync the 3-tab Google Doc.
