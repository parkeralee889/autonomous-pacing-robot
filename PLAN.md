# Autonomous Track & Field Pacing Robot — Project Plan

> Local working blueprint for building and validating an autonomous 400 m track pacing robot.

## 1. Project Overview & Goals
- **Objective:** Build an autonomous ground vehicle that paces runners around a standard 400 m oval track at a programmed workout pace (**4:00–8:00/mile**, ~**7.5–15 mph / 3.35–6.7 m/s**).
- **Power Headroom:** Design drivetrain and gearing for **20+ mph** top speed so sustained pacing at 10–15 mph runs at ~35–50% power, preventing thermal throttling over multi-mile sessions.
- **Core Technical Goal:** Feature a custom real-world **Machine Learning** lane-perception model running live on the Raspberry Pi 5.
- **Timeline & Budget:** **2–4 months**; **~$650–$700** target hardware spend (lenient on 3D-printing filament and spare R&D parts).
- **Available Resources:** Desktop PC with **NVIDIA RTX 3070 (8 GB VRAM)** for local ML training/auto-labeling, 3D printer + CAD workflow, and regular access to a 400 m track for real-world data collection and testing.

---

## 2. Mechanical & Chassis Plan
- **Hybrid Build Approach:** Start from a factory-assembled 1/10-scale RC chassis (keeping factory oil-filled shocks, steering linkage, axles, and differentials intact) and 3D-print only the upper mounting deck, anti-vibration camera mount, and electronics mounts/enclosures (see [docs/cad_reference_models.md](./docs/cad_reference_models.md) and [docs/top_mount_design_v2.pdf](./docs/top_mount_design_v2.pdf)).
- **Locked-In Base Vehicle ([docs/car_mechanical_bom.md](./docs/car_mechanical_bom.md), ~$406.93 core subtotal):**
  - **Traxxas Ford Fiesta ST Rally BL-2s AWD (`#74154-4`, $329.95):** Pre-assembled 1/10 AWD platform built on the Traxxas **`#7422` Low-CG (LCG) chassis tub** with factory **Extreme Heavy Duty (EHD) suspension (`#9038`/`#9039` shock towers)**, long-travel oil-filled Ultra Shocks, **21 mm ground clearance** (safe for outdoor track debris), clipless rally body, `165 × 50 × 23/26 mm` battery bay, BL-2s 3300 KV brushless motor, and separate waterproof ESC & receiver.
  - **Battery & Charging (`~$65` for 2 packs):** **Ovonic 2S 7200 mAh 130C hard-case LiPo two-pack (`B0D95KXNSJ`, XT60 + included XT60→TRX adapters)** (~30–40 min / ~6–8 miles per pack at 12 mph; ~60–80 min across both packs). Uses existing **SkyRC e3** 2S/3S JST-XH balance charger, **LiPo fireproof safety bag**, and user-owned **XT60 male** connectors (test with included adapters during Traxxas's 30-day ESC warranty before soldering XT60 directly onto the ESC).
- **Suspension & Vibration Isolation:** Run **100% stock** Fiesta long-travel oil Ultra Shocks + included snap-on preload spacer clips (no aftermarket springs or shock oil needed for the ~400 g electronics / ~750–800 g full printed upper-deck stack incl. ~240 g USB battery pack), bolt the upper deck onto stay-on PETG shock-tower adapters with bottom-inserted `M3` brass heat-set inserts + an optional `2 mm` damping gasket (with captive DIN 985 Nyloc locknuts on deck joints in Prototype 4), and isolate the forward camera (fixed **`12°`** downward pitch monolithic mount) with M2 × 6.6 mm silicone FPV anti-vibration dampers.

---

## 3. Compute, Electronics & Safety
*(Core electronics subtotal: **$299.84** · Combined v1 total: **~$706.77** ($696.77–$716.77 across the $55–$75 Ovonic range; $6.77 above target at the $65 midpoint) — see [docs/electronics_bom.md](./docs/electronics_bom.md).)*
- **Main Compute:** **Raspberry Pi 5 (8 GB)** + Official Active Cooler (`SC1148`) + SanDisk Extreme 64 GB microSD, running **CPU-only ONNX Runtime / NCNN for v1** (target 60 FPS, measure RAM use on the robot) **and handling all v1 steering/ESC hardware PWM and Hobbywing RPM GPIO interrupts directly in Python** (single-board v1; PCIe slot remains open for an optional AI HAT+ in v2/v3).
- **Phone Control (v1 & Optional v2):** Built-in Pi 5 Wi-Fi hotspot + phone web UI for v1. The **Seeed Studio XIAO ESP32-S3 + Wio-SX1262 LoRa Kit (`102010611`)** is deferred to v2 optional upgrades solely as a plug-in USB long-range phone radio bridge (all v1 car wiring stays on the Pi 5).
- **Hardware Safety Override:** Existing **RadioMaster TX16S (4-in-1 `MULTI`)** + **FlySky FS-iA10B** 10-ch PWM receiver + **Pololu 4-Channel RC Servo Multiplexer (`#2806`, assembled)** so flipping one switch hands steering & throttle back to manual control in milliseconds even if onboard software hangs.
- **Power Isolation:** Dedicated **user-owned USB battery pack** (`144.32 × 67.13 mm`, short-side ports, verify 5 V / 3 A+ USB-C output) powering the Pi 5 and camera—electrically isolating compute from motor voltage sags without soldering (optional single-battery Pololu `D24V50F5` regulator noted in [docs/electronics_bom.md](./docs/electronics_bom.md)).
- **Sensors:**
  - **Camera:** **ELP AR0234 (`ELP-USBGS1200P01-H110`, `B0C3C5P44Y`) 2 MP 90 FPS USB RGB Global-Shutter Camera** (110°/112° no-distortion M12 lens; Official Raspberry Pi Global Shutter IMX296 + 6 mm CS lens noted as CSI fallback in [docs/electronics_bom.md](./docs/electronics_bom.md)).
  - **Speed:** **Hobbywing brushless RPM sensor (`86060041`)** on motor phases wired directly to a Pi 5 3.3 V GPIO pin (no wheel magnets required).

---

## 4. Machine Learning & Vision Methodology
- **Phased ML Roadmap:**
  - **v1 (Core POC):** Modular **Vision Lane-Perception CNN + Pure Pursuit Geometric Steering** (`RGB Frame -> Single-Stripe Row-Anchor Points -> Curve Fit -> Pure Pursuit -> Servo Angle`).
  - **v2 (Post-POC Safety):** Lightweight obstacle/person/hurdle detection (`YOLOv8n` / `YOLO11n`) on the forward camera for automatic safety braking.
  - **v3 (Stretch Goal):** Rear-facing camera runner tracking and automated split analytics ("Smart Rabbit").
- **Why Modular Vision + Pure Pursuit:** Avoids sim-to-real oscillation at 15 mph and human RC thumb jitter from end-to-end behavioral cloning, scales cleanly across 4–18+ mph via speed-adjusted lookahead without retraining, enables visual line-overlay debugging, and natively supports future line-offset riding.
- **Model & Capture Specs:** Compact **point-prediction (row-anchor)** CNN (~1M–5M parameters, e.g., MobileNetV3-Small) taking **RGB** input cropped (~top 35% sky/bleachers removed) and downscaled to **`320x180`**, predicting horizontal column bins + visibility for a single target stripe across fixed image rows, targeting **60 FPS live** on the Pi 5 CPU.
- **Dataset & Active Learning Pipeline (RTX 3070):**
  - Collect video at **2–4 mph** (plus ~10–20% at 10–15 mph for real suspension vibration) while intentionally weaving gently to capture off-center recovery angles; sample training frames at **~2–3 FPS** to avoid near-duplicate frames.
  - Bootstrap via **Active Learning**: manually label ~100–150 starter frames (CVAT / Roboflow) -> train v0 on the RTX 3070 -> auto-label ~1,000+ frames using v0 or **SAM 2** -> manually fix only the tricky shadow/glare frames.
  - Apply heavy training augmentations (synthetic shadows, glare/brightness, track hue shifts, horizontal flips, slight tilts) to generalize across weather and track surfaces.

---

## 5. Pacing & Lane Following (v1)
- **Driving Path (v1):** Drive centered directly over a single white lane line.
- **Pacing (v1):** Hold a single constant ground speed matching the exact pace entered on the phone—no lane-length scaling and no curve speed adjustments in v1. The Pi estimates actual speed from the **Hobbywing motor RPM** sensor using the car's gear ratio and tire diameter (optional future optimization: fine-tune the RPM-to-speed conversion over a known track distance for tighter split accuracy) and adjusts throttle to stay on target.

---

## 6. Repository Folder & File Architecture
High-level visual map of the **v1 folder architecture**, showing what happens in each folder and where key project information lives.

```mermaid
flowchart TD
    %% Color Palette (High contrast in light & dark themes)
    classDef docs fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#1e1b4b
    classDef cad fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#431407
    classDef cfg fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#451a03
    classDef robot fill:#d1fae5,stroke:#059669,stroke-width:2px,color:#022c22
    classDef ml fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#172554
    classDef ops fill:#fce7f3,stroke:#db2777,stroke-width:2px,color:#500724
    classDef storage fill:#f1f5f9,stroke:#64748b,stroke-width:2px,stroke-dasharray: 5 5,color:#0f172a

    subgraph PLAN_ZONE["1. Planning & Hardware Truth"]
        DOCS["docs/ + PLAN.md\n• Project roadmap & milestones\n• Mechanical & electronics BOMs\n• Wiring diagram & pinouts\n• Measured chassis dimensions"]:::docs
    end

    subgraph BUILD_ZONE["2. Physical Build (Windows PC)"]
        CAD["cad/\n• Single params.py for chassis dims\n• Parametric deck, riser & camera mast\n• Exports STL/3MF for Bambu P2S"]:::cad
    end

    subgraph TUNING_ZONE["3. Settings & Safety Trims"]
        CFG["config/\n• calibration.yaml: servo trims, ESC neutral, RPM scale\n• robot.yaml: crop, FPS, Pure Pursuit & PID gains"]:::cfg
    end

    subgraph CORE_ZONE["4. The Robot Brain (Runs on Pi 5 & PC Replay)"]
        ROBOT["src/pacer/\n• Shared image crop & preprocessing\n• Perception: ONNX ML lane detector\n• Control: Pure Pursuit steering + RPM pacing\n• Pi 5 hardware I/O + phone Wi-Fi web UI"]:::robot
    end

    subgraph TRAIN_ZONE["5. Offline ML Factory (RTX 3070 PC)"]
        ML["ml/\n• Extract frames from track videos\n• Active learning & PyTorch training\n• Evaluate accuracy & Pi 5 FPS\n• Export ONNX + metadata contract"]:::ml
    end

    subgraph OPS_ZONE["6. Pi Setup, Bench Tools & Tests"]
        OPS["pi/ + scripts/ + tests/\n• Pi 5 hotspot, systemd & camera udev rule\n• Bench servo/ESC/RPM/FPS check tools\n• Deploy to Pi & pull track videos\n• Fast PC unit tests (no car needed)"]:::ops
    end

    subgraph BIG_ZONE["7. Large Local Files (Gitignored)"]
        DATA["data/\n• Raw track videos & telemetry\n• Session-grouped frames & labels"]:::storage
        MODELS["models/\n• PyTorch checkpoints (.pt)\n• Pi-ready bundles (.onnx + metadata)"]:::storage
    end

    %% High-Level Flows
    DOCS -->|"Audited dimensions"| CAD
    DOCS -->|"Wiring & specs"| OPS
    CFG -->|"Safe trims & gains"| ROBOT
    OPS -->|"Deploys code & sets up Pi 5"| ROBOT
    ROBOT -->|"Records track sessions"| DATA
    DATA -->|"Feeds training & labeling"| ML
    ROBOT -.->|"Shares exact preprocess"| ML
    ML -->|"Exports verified model"| MODELS
    MODELS -->|"Loaded at 60 FPS on Pi 5"| ROBOT
```

*(Dashed gray boxes = **gitignored** local storage so huge videos and model weights never bloat Git.)*

### Quick Cheat Sheet: Where Everything Important Lives

| Folder | Color | What Happens Here | Key Information Held Inside |
| :--- | :--- | :--- | :--- |
| **`PLAN.md` + `docs/`** | Purple | Project source of truth | Roadmap, BOMs, budgets, wiring diagram, pinouts, track safety checklist, measured Fiesta ST Rally CAD specs |
| **`cad/`** | Orange | 3D modeling & printing | All chassis coordinates/tolerances (`params.py`), parametric deck/mast scripts, and local STL/3MF exports |
| **`config/`** | Gold | Tuning without touching code | **Physical trims** (`calibration.yaml`: steering center, ESC neutral, RPM scale) kept separate from **algorithm settings** (`robot.yaml`: crop, lookahead, PID) |
| **`src/pacer/`** | Green | Core robot software | Camera capture, shared preprocessing, ONNX ML lane detector, Pure Pursuit steering, RPM speed control, safety watchdog, phone UI, and PC video replay |
| **`ml/`** | Blue | RTX 3070 training pipeline | Frame extraction, labeling helpers, PyTorch training, model evaluation, and ONNX export |
| **`pi/` + `scripts/` + `tests/`** | Pink | Setup, bench bring-up & safety checks | Pi 5 Wi-Fi hotspot/auto-start/camera rules, bench calibration tools, Windows↔Pi sync scripts, and hardware-free unit tests |
| **`data/`** | Gray *(ignored)* | Track video & datasets | Dated track recordings, extracted frames (grouped by session), labels, and train/val/test splits |
| **`models/`** | Gray *(ignored)* | Trained AI weights | RTX 3070 `.pt` checkpoints and Pi-ready `.onnx` + `metadata.json` deployment bundles |

### The 1-Sentence Mental Model

- **Designing or ordering?** → `PLAN.md` & `docs/`
- **3D printing parts?** → `cad/`
- **Adjusting trims or speeds?** → `config/`
- **Changing how the car sees or drives?** → `src/pacer/`
- **Training a better lane model on your RTX 3070?** → `ml/` (reading from `data/`, writing to `models/`)
- **How will the Pi steer and hold pace?** → [Raspberry Pi software plan](./docs/raspberry_pi.md)

---

## 7. Build Roadmap & Milestones
- [ ] **Phase 1 — Hardware BOM & Repo/Doc Setup:** Finalize mechanical + electronics BOM and initialize Git repository (`.gitignore`, public `README.md`).
- [ ] **Phase 2 — Mechanical Integration & Manual RC Bring-Up:** CAD/3D-print top deck, camera mount, and enclosures; wire power, Pi 5 PWM/RPM GPIO, and RC override mux; verify fail-safe takeover on a track.
- [ ] **Phase 3 — Track Data Collection & Replay Pipeline:** Record multi-condition track footage, build the PC video-replay overlay tool, and implement Pure Pursuit steering.
- [ ] **Phase 4 — Custom ML Lane Model:** Run the RTX 3070 active-learning pipeline, export to ONNX/NCNN at 60 FPS on Pi 5 CPU, and validate lane-tracking accuracy and stability on PC replays and live track runs.
- [ ] **Phase 5 — Closed-Loop Pacing & Lap Accuracy:** Integrate closed-loop motor RPM speed control and validate 400 m–3,200 m split accuracy with a runner.
- [ ] **Phase 6 — Post-POC Extensions (v2+):** Add forward obstacle safety braking, selectable line-offset riding, multi-lane pacing, optional **XIAO ESP32-S3 + Wio-SX1262** USB LoRa long-range phone bridge, and optional rear runner tracking.

---

## 8. Open Decisions Before Ordering
- **Fasteners & Standoffs (Resolved):** M2/M2.5/M3 screw/washer/nut kit (`B0FF4W7X12`), M2–M8 nyloc locknuts (`B0D817NBYV`), and M2–M6 brass heat-set inserts (`B0FVS6W7RF`) are ordered. No purchased standoffs—any required standoffs (e.g., Pi 5 `≥ 3–4 mm` clearance) will be **3D-printed**.
- **Repo Setup:** `.gitignore`, v1 folders, and placeholder `README.md` are initialized; expand `README.md` into a full portfolio page once build/results progress.
