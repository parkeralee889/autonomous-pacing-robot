# Code-Based CAD Dimensions, Mounting-Hole & Official Drawing Spec Sheet

[Mechanical & power BOM](./car_mechanical_bom.md) · [Electronics & compute BOM](./electronics_bom.md) · Dimensions & official CAD spec sheet (December 20, 2026)

## CAD Coverage Summary

- **Official Manufacturer 3D STEP Models (No Login):**
  - **Raspberry Pi 5** (`RaspberryPi5-step.zip`)
  - **Pololu 4-Ch RC Servo Multiplexer #2806** (`pololu-4-channel-rc-servo-multiplexer.step`, `0J2022`)
  - **Seeed Studio XIAO ESP32-S3** (`seeed-studio-xiao-esp32s3-3d_model.zip`) *(Optional v2 LoRa phone bridge)*
- **Official Manufacturer 3D STEP (Free GrabCAD Login):**
  - **Seeed Studio Wio-SX1262 for XIAO** (`wio-sx1262-for-xiao-1` — *Optional v2 LoRa phone bridge*; official Seeed upload on GrabCAD)
- **Official 2D Mechanical Drawings / Datasheets:**
  - **Traxxas Ford Fiesta ST Rally BL-2s (`#74154-4`)** (exploded views + Parts List PDF; direct caliper measurement required) and **Raspberry Pi 5 Active Cooler (`SC1148`)** (in addition to 2D PDFs/DXF for **Raspberry Pi 5** and **Pololu `#2806`**).
- **Parametric Keep-Out Box Models (No Official CAD; Verify With Calipers):**
  - **ELP AR0234 USB Camera (`ELP-USBGS1200P01-H110`)**, **Ovonic 2S 7200 mAh LiPo (`B0D95KXNSJ`)**, **Anker Zolo 10K (`A1688`)**, **Hobbywing RPM Sensor (`86060041`)**, **XT60 mated pair**, **FlySky FS-iA10B**, and **Okxiri Brass Heat-Set Threaded Inserts (`B0FVS6W7RF`)**.

## Code-Based CAD Tips (`Build123d` / `CadQuery`)

For code-based CAD (`Build123d` / `CadQuery`), exact millimeter envelopes, mounting-hole pitches, fastener sizes, and port/cable keep-out volumes drive parametric geometry directly—you do not need bulky community meshes to design an accurate upper deck, mast, or enclosure. Load the **2 v1 official no-login STEP files** (**Raspberry Pi 5**, **Pololu #2806**) via `import_step(...)` as 3D collision-check ghosts when verifying tight assemblies (plus the optional **Seeed XIAO ESP32-S3** STEP only if reserving deck space for the v2 LoRa phone bridge), and model all other boards, batteries, and sensors cleanly as parametric keep-out boxes with explicit port and bend-radius clearances.

> [!NOTE]
> **Account Requirements:** Official manufacturer downloads (**Raspberry Pi**, **Pololu**, **Seeed**, **Traxxas**) require **no login**. Only **GrabCAD** requires a free login, and only for the optional v2 **Wio-SX1262** LoRa phone-bridge STEP (`wio-sx1262-for-xiao-1`). All community GrabCAD uploads have been removed.

---

## 1. Chassis, Power & Mechanical Hardware

| Part | Envelope (L × W × H) & Weight | Mounting Pattern & Fasteners | Port / Cable / Z Keep-Outs | Official Reference (STEP / PDF / DXF) |
| :--- | :--- | :--- | :--- | :--- |
| **Traxxas Ford Fiesta ST Rally BL-2s (`#74154-4`, `#7422` LCG tub)** | `535 × 281 × 206 mm` overall w/ body; `324 mm` wheelbase; `21 mm` ground clearance; `165 × 50 × 23/26 mm` battery bay · `2.63 kg` bare / `2.77 kg` w/ body | Primary anchors measured (see Section 6 for full 3D coordinates): `#9039` rear `M3` pre-threaded vertical holes at **`38.43 mm`** pitch in `6.5 mm` OD pockets; `#9038` front `M1` `2.5 mm` untapped M3 pilots at **`~38.2–38.5 mm`** pitch; `M1→M3 = 323.0 ± 2.0 mm`; optional `#7422` steering deck `M2` at `25.0 mm` pitch. Clipless body mounts (no vertical posts; legacy MIT/F1TENTH holes do **not** match) | `140.5 mm` mid-tub outer width; `103.0 mm` front full-lock + full-compression tire gap (`≤ 95 mm` front deck neck); `~41–52 mm` max mid-tub obstacle envelope (after removing blue Rx antenna tube); `#9038` `31.26 mm` raised center ridge (`≥ 34 × 8 mm` arch); `#9039` raised outer shoulders / shock caps (`≤ 46 mm` rear saddle foot); `21 mm` under-chassis clearance | [Ford Fiesta ST Rally BL-2s (`74154-4`)](https://traxxas.com/ford-fiesta-st-rally-bl-2s-74154-4) · [Chassis Exploded View (JPG)](https://traxxas.com/media/Traxxas/Mapfile/ExplodeView/10010395/74154-4_Rally_TQi_explodedviews_260106_74154-4-Chassis-Assembly.jpg) · [Parts List (PDF)](https://traxxas.com/media/productattach/C-74154-4/3/74154-4_parts.pdf) |
| **Ovonic 2S 7200 mAh 130C Hard-Case LiPo (`B0D95KXNSJ`, XT60)** | `139.5 × 47.5 × 26.0 mm` · `360 g` (official net weight) | Stock `#7422` battery tray w/ hold-down flipped to `26 mm` setting | Side-exit XT60 power + 3-pin JST-XH balance leads; top-deck cutout/access for battery swaps | [Amazon B0D95KXNSJ Specs](https://www.amazon.com/dp/B0D95KXNSJ) |
| **Anker Zolo 10K Power Bank (`A1688`)** | `109.9 × 65.5 × 25.0 mm` · `~217–223 g` | Custom 3D-printed cradle/strap (`+0.5–1.0 mm` fit clearance; no screw holes) | `13.7 cm` built-in USB-C cable/loop exit, side power button, USB-C & USB-A port faces | [Anker A1688 Product Specs](https://www.anker.com/products/a1688) |
| **Hobbywing Brushless RPM Sensor (`86060041`)** | `23.0 × 10.0 × 2.0 mm` · `6 g` (w/ wires) | Zip-tie / double-sided tape or snap slot on deck | End exit relief for 2 motor-phase tap wires + 3-pin servo lead | [Hobbywing 86060041 Specs](https://www.hobbywingdirect.com/products/rpm-sensor) |
| **XT60 Cable Connectors (Male / Female, Mated Pair)** | `20.5 × 15.5 × 8.1 mm` (mated plastic body, excl. wires); `7.2 mm` pin pitch; `3.5 mm` bullets | Free-hanging or optional 3D-printed deck cable clip | Rear heat-shrink & 12 AWG silicone wire bend radius (`≥15 mm` each end) | *Box-model from standard AMASS XT60 dimensions* |
| **Okxiri 420-pc Brass Heat-Set Threaded Inserts (`B0FVS6W7RF`, `XMKJ1210-LMTQJ`)** | **`M2`:** `L = 2, 4 mm`, `OD = 3.2 mm` (60× ea)<br>**`M2.5`:** `L = 2.5, 4 mm`, `OD = 3.5 mm` (40× ea)<br>**`M3`:** `L = 4, 6, 8 mm`, `OD = 5.0 mm` (40× ea)<br>*(Also in kit: `M4` `4/6/8 × 6.0 OD` [20× ea], `M5` `6/8/10 × 7.0 OD` [10× ea], `M6` `8/10 × 8.0 OD` [5× ea]; 420 pcs total)* | Knurled brass heat-set inserts for PETG 3D-printed bosses/joints (`M2.5` for Pi 5 bosses; `M3` for 2-piece deck lap joint, front riser & camera mast; install w/ soldering iron at ~230–250 °C) | Listing omits pilot-hole IDs — test-print PETG holes ~`0.3–0.5 mm` under OD (`~2.8–2.9 mm` for `M2`, `~3.1–3.2 mm` for `M2.5`, `~4.5–4.6 mm` for `M3`), keep `≥1.5–2.0 mm` radial wall around bore & `≥+1.0–1.5 mm` extra depth below insert for melted PETG overflow | [Amazon B0FVS6W7RF Specs](https://www.amazon.com/dp/B0FVS6W7RF) *(dimensions from product gallery chart; verify OD with calipers)* |

---

## 2. Compute, Cooling & Camera

| Part | Envelope (L × W × H) & Weight | Mounting Pattern & Fasteners | Port / Cable / Z Keep-Outs | Official Reference (STEP / PDF / DXF) |
| :--- | :--- | :--- | :--- | :--- |
| **Raspberry Pi 5 (2 GB / 4 GB / 8 GB)** | `85.0 × 56.0 × ~16.0 mm` (PCB `1.6 mm` + Ethernet/USB ports) | **4× M2.5** holes on **`58.0 × 49.0 mm`** pitch (offset `3.5 mm` from PCB edges) | USB-C power + micro-HDMI (long side), 4× USB-A + RJ45 (short end), microSD card pull-out clearance (opposite short end), PCIe FFC latch, GPIO 40-pin header | [Official 3D STEP (ZIP)](https://datasheets.raspberrypi.com/rpi5/RaspberryPi5-step.zip) · [Mechanical Drawing (PDF)](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf) |
| **Raspberry Pi 5 Active Cooler (`SC1148`)** | `63.50 × 42.50 × 13.70 mm` heatsink/blower (sits over Pi 5 SoC; verify total Z above PCB in PDF) | Spring-loaded push-pins into dedicated Pi 5 cooler holes (protrude slightly below PCB—allow `≥3 mm` standoff clearance under Pi 5!) | Unobstructed top intake airflow above blower fan + side exhaust | [Official Mechanical Drawing (PDF)](https://datasheets.raspberrypi.com/cooling/raspberry-pi-active-cooler-mechanical-drawing.pdf) |
| **ELP AR0234 Color Global-Shutter USB Camera (`ELP-USBGS1200P01-H110`, `B0C3C5P44Y`, M12)** | `38.0 × 38.0 mm` PCB (official); verify total Z & M12 lens protrusion with calipers | **4× M2** corner holes (verify exact pitch & ~2.0–2.2 mm ID with calipers; mount via `M2 × 6.6 mm` silicone dampers seated in ~3.5–4.0 mm bracket holes) | Clear 112° HFOV / 82° VFOV cone in front of M12 lens; rear `4P-2.0mm` USB connector & cable slack S-loop; open rear airflow | [ELP Official Specs (`USBGS1200P01-H110`)](https://www.elpcctv.com/elp-1200p-90fps-ar0234-sensor-global-shutter-usb-camera-with-m12-no-distortion-112-degrees-lens-p-733.html) |

---

## 3. RC Override & Receiver

| Part | Envelope (L × W × H) & Weight | Mounting Pattern & Fasteners | Port / Cable / Z Keep-Outs | Official Reference (STEP / PDF / DXF) |
| :--- | :--- | :--- | :--- | :--- |
| **Pololu 4-Ch RC Servo Multiplexer, Assembled (`#2806`, PCB `rcm01b`)** | `24.64 × 24.64 mm` (`0.97" × 0.97"`); vertical male header pins `~8.5 mm` above PCB · `4.3 g` (assembled) | **No PCB screw mounting holes** — secure in a 3D-printed snap-in pocket/cradle or VHB foam tape | Vertical Z-clearance `≥22 mm` above PCB for plugged-in 3-pin servo/Rx female housings (`~14 mm` plug body + wire bend) | [Official 3D STEP (`0J2022`)](https://www.pololu.com/file/0J2022/pololu-4-channel-rc-servo-multiplexer.step) · [Dimension Diagram PDF (`0J2021`)](https://www.pololu.com/file/0J2021/pololu-4-channel-rc-servo-multiplexer-dimensions.pdf) · [Pin Drill Guide DXF (`0J1009`)](https://www.pololu.com/file/0J1009/rcm01b-drill.dxf) |
| **FlySky FS-iA10B 10-Ch PWM Receiver** | `47.0 × 33.1 × 14.7 mm` · `19.3 g` | 3D-printed snap-in deck cradle or VHB foam tape (wider than the stock Traxxas waterproof receiver box; no PCB screw holes) | Horizontal end-exit 3-pin PWM headers (`≥20 mm` rear plug + wire clearance); dual `150 mm` copper-tube antennas routed away from power wires | *Box-model from official FlySky dimensions* |

---

## 4. Optional & Future Upgrade Parts (v2+)

| Part | Envelope (L × W × H) & Weight | Mounting Pattern & Fasteners | Port / Cable / Z Keep-Outs | Official Reference (STEP / PDF / DXF) |
| :--- | :--- | :--- | :--- | :--- |
| **Seeed Studio XIAO ESP32-S3 + Wio-SX1262 Kit (`102010611`)** *(Optional v2 LoRa phone bridge)* | `21.0 × 17.8 mm` PCB footprint; `~21 mm` stacked Z-height w/ pin headers (`22.0 × 23.0 × 57.0 mm` w/ official kit enclosure) | Pin-header socket, custom snap-in cradle, or official kit enclosure | Front USB-C serial port, **two U.FL/IPEX coax antenna pigtails** (915 MHz LoRa + 2.4 GHz Wi-Fi/BLE), and external LoRa antenna clearance | [Official XIAO 3D STEP (ZIP)](https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/seeed-studio-xiao-esp32s3-3d_model.zip) · [Official Wio-SX1262 STEP (GrabCAD, Seeed upload)](https://grabcad.com/library/wio-sx1262-for-xiao-1) |

---

## 5. Parts Requiring Caliper Verification Before Printing

1. **Traxxas Ford Fiesta ST Rally BL-2s (`74154-4`):** Core XY anchors, tub width, front full-lock tire clearance, and tub obstacle envelope are measured and audited (see **Section 6**). Before final production printing, dry-fit Prototype #1 to verify the **modular bolt-on front riser block height** (`M5b − M5a`, estimated `~14–18 mm` vs. `~3.4 mm` due to rear bulkhead step / prop tilt), `#9039` inner saddle wall width, and optional `M1`/`M3` bore depths for exact M3 screw lengths.
2. **Anker Zolo 10K (`A1688`):** Verify the integrated USB-C cable exit radius, side power button placement, and USB-C / USB-A port reliefs.
3. **ELP AR0234 Camera (`ELP-USBGS1200P01-H110`) & `M2 × 6.6 mm` Dampers:** Measure exact 4-corner mounting-hole pitch and bore diameter on the `38 × 38 mm` PCB, M12 lens barrel protrusion, rear `4P-2.0mm` USB pigtail bend radius, and the `M2 × 6.6 mm` damper groove diameter (`~3.5–4.0 mm`) before printing the camera mast.
4. **FlySky FS-iA10B Receiver:** Verify deck-cradle fit (`47.0 × 33.1 × 14.7 mm`) and allow `≥20 mm` rear bend clearance for the 3-pin servo leads plus dual `150 mm` antenna routing.
5. **XT60 Cable Connectors:** Verify physical mated housing dimensions (`~20.5 × 15.5 × 8.1 mm`) and 12 AWG silicone wire bend radius if printing a deck cable clip.
6. **Optional v2 LoRa Stack Heights & Pigtails:** Only if adding the v2 **XIAO ESP32-S3 + Wio-SX1262** USB LoRa phone bridge, verify physical stack height and IPEX antenna pigtail clearance.
7. **Okxiri Brass Heat-Set Threaded Inserts (`B0FVS6W7RF`):** Measure actual knurled OD & length on the `M2` (`3.2 mm`), `M2.5` (`3.5 mm`), and `M3` (`5.0 mm`) inserts with calipers and print a quick PETG test-hole coupon on the Bambu Lab P2S (listing does not publish recommended hole diameters) before printing the full deck and Pi 5 bosses.

---

## 6. Measured Chassis Reference & Upper-Deck CAD Envelope (`#74154-4`, Dec 20, 2026)

### Coordinate System & Build Constraints

- **Origin `(X = 0, Y = 0, Z = 0)`:**
  - **`X` (`+X` = forward toward front bumper):** `X = 0` at the **rear blue shock tower (`#9039`) `M3` mounting-hole centerline**.
  - **`Y` (lateral, symmetric):** `Y = 0` on the vehicle/driveshaft centerline (`+Y` = left / battery tray side, `−Y` = right / ESC & receiver side).
  - **`Z` (`+Z` = upward):** `Z = 0` on the **flat underside (belly) of the `#7422` chassis tub**.
- **Chassis Configuration:** Stock red clipless rally body shell, tall black rear clipless body-mount gantry (`#7417` rear), **and tall black front clipless arch (`#7417` front, held by 2 horizontal M3 side screws in the bumper sockets)** are all **removed**. The low flat `#7434` front foam bumper and `TRX` upper clamp plate stay fully intact and mechanically decoupled from the autonomy deck for crash absorption. Stock flexible blue receiver antenna tube will be removed/rerouted when migrating from the stock Traxxas receiver to the **FlySky FS-iA10B**.
- **Printer & Fabrication Strategy:** Target printer is a **Bambu Lab P2S (`256 × 256 × 256 mm`)**, using **PETG** (recommended for outdoor sunny track heat resistance). Because the full deck spans **`~335–345 mm` long × `~135–140 mm` wide** (exceeds bed even diagonally), model it as a **2-piece bolted lap-joint deck** (each half `≤ 200 mm` long, printed flat with `≥ 12–15 mm` longitudinal stiffening ribs and `4–6× M3` lap bolts) plus a **separate bolt-on front riser block** at `M1`. No purchased standoffs or metal hex spacer poles will be used—all risers, spacers, and integral `≥ 4 mm` Pi 5 standoff bosses must be **3D-printed**, paired with steel `M3`/`M2.5`/`M2` screws, nyloc locknuts, and optional brass heat-set inserts.
- **Deck Packaging Layout:** Arrange the **Anker Zolo 10K (`109.9 × 65.5 mm`)** and **Raspberry Pi 5 (`85.0 × 56.0 mm`)** **fore-aft** (side-by-side leaves only `~19 mm` on a `140 mm` deck, which is too tight for cradle walls and USB-C cable bend radius). Place the **FlySky FS-iA10B (`47.0 × 33.1 mm`)** and **Pololu `#2806` (`24.64 × 24.64 mm`)** alongside the narrower fore-aft cores. Keep **`≥ 3 mm` standoff bosses under the Pi 5 PCB** for the Active Cooler (`SC1148`) push-pins, and keep the **`+Y` battery side clear below the deck** so the `26 mm` Ovonic LiPo can slide out without unbolting the deck.

### Audited Measurement Table

| ID | Feature / Landmark | CAD Coordinates / Target Value | Raw Measurements & Audit Notes | Geometry, Fastener & Tolerance Instructions |
| :--- | :--- | :--- | :--- | :--- |
| **M3** | **Rear blue shock tower (`#9039`) — Primary Rear Anchor** | `X = 0.0 mm`<br>`Y = ±19.22 mm` (`38.43 mm` pitch)<br>`Z ≈ 96–100 mm` *(audit est. from flat belly; caliper read `87.85 mm` from stepped rear bulkhead w/ `+5 mm` zero offset → `82.8 mm` raw opening)* | `44.93 mm` (pocket outer-to-outer), `31.92 mm` (pocket inner-to-inner) → `38.425 mm` midpoint; pocket OD `6.505 mm` | **2× vertical pre-threaded M3 holes** (`+Z`) inside `~6.5 mm` OD recessed pockets on a flat saddle. **Shoulder & shock-cap keep-out:** Raised outer blue shoulders sit `~5–7 mm` higher than the saddle (`~50–51 mm` inner wall width), and rear shock caps sit directly ahead of `#9039` higher than the saddle. Keep rear foot **`≤ 46.0 mm` wide** (or step deck underside `≥ 10–12 mm` above saddle before widening). Use `3.5 mm` thru-holes (or `±0.4 mm` Y-slots). |
| **M3-Lip** | **Rear `#9039` back-edge overhang** | Rear vertical face at `X = −6.1 mm` | `4.71 mm` (rear flat face → rear edge of M3 bore) | `4.71 + ~1.3–1.4 mm` (half M3 bore) = **`6.0–6.1 mm`** to hole centerline. Terminate rear deck edge around `X = −6.0` to `−8.0 mm`. |
| **M1** | **Front blue shock tower (`#9038`) — Primary Front Anchor** | `X = +323.0 mm` (`±2.0 mm`, `M4a`)<br>`Y = ±19.2 mm` (`38.2–38.5 mm` pitch)<br>`Z ≈ 80–82 mm` *(audit est. from flat belly; caliper read `84.44 mm` from front kick-up w/ `+5 mm` zero offset → `79.4 mm` raw opening)* | Centered reads: `38.23 mm`, `37.68 mm` (biased low by outside-jaw tips); boss outer `45.88 mm` / center ridge `31.26 mm` (mid `38.57 mm`). Tape `M4a`: `12 15/16"`–`13 0/16"` (`329.4 mm` avg) − `6.05 mm` lip | **2× vertical untapped M3 pilot bores (`2.5 mm` ID)** in raised blue bosses (`~7.3 mm` OD). Use standard steel `M3` screws (`4–5 mm` flange thickness, dry-fit screw length before tightening). **Design around Z-step & ridge:** Make the front `#9038` riser a **separate bolt-on block** (initial dry-fit target `~14–18 mm` below `#9039` saddle vs. `~3.4 mm` unlevel reading; fast to reprint once dry-fit on the chassis). Cut an open **`≥ 35 mm` wide × `≥ 10 mm` high center arch** to clear the **`31.26 mm` raised blue center ridge** (`~4–6 mm` above `M1` bosses). Add **`±0.6 mm` lateral Y-slots** (`3.4 × 4.6 mm`) at `M1` and **`±3.0 mm` fore-aft X-slots** at the 2-piece lap joint (absorbs `±2.0 mm` `M4a` tolerance). |
| **M2** | **Gray `#7422` steering deck screws — Optional Secondary Anchor** | `X ≈ +310–311 mm` (`M4b`)<br>`Y = ±12.50 mm` (`25.0 mm` pitch) | Pitch: `25.05 mm` center-to-center; tape `M4b`: `12 7/16"`–`12 1/2"` (`~316–317 mm`) − `6.05 mm` | **2× pre-installed vertical M3 button-head screws** on the gray V-shaped steering bellcrank top plate (`~12.5–13.5 mm` behind `M1`). Optional—not required for a tower-to-tower bridge unless extra front stiffness is wanted. |
| **M6a** | **Mid-chassis `#7422` gray honeycomb tub width** | **`140.5 mm`** (`Y = ±70.25 mm`) | `140.5 mm` outer-to-outer across gray honeycomb walls | Valid across the mid-tub zone between front and rear tires only (`~195–205 mm` clear fore-aft span). Main center deck runs **`~135–140 mm` wide**, then tapers inward for the wheel wells ahead of `M1` and behind the rear tires. |
| **M8** | **Front-tire full-lock + full-compression clearance** | **`103.0 mm`** (`Y = ±51.5 mm`) | `103.0 mm` narrowest inner gap between front tires at full steering lock + shocks bottomed out | **Critical front keep-out:** Taper the front deck neck (`X ≈ +240` to `+325 mm`) to **`≤ 95.0 mm` wide** (`Y = ±47.5 mm`, giving `≥ 4.0 mm` rub margin per side). |
| **M9** | **Center tub max vertical keep-out (Rx box & wiring)** | Receiver box top `≈ 40.9–45.9 mm` *(see note)*<br>ESC battery/motor wire loops **`~46–52 mm`** | Caliper LCD `45.92 mm` on Rx box (audit flagged `~5.0 mm` zero offset → `~40.9 mm` jaw opening; user noted Rx box felt accurate). Stiff 16 AWG red/black leads + Traxxas plug arch slightly higher (`~46–52 mm`) | Leaves **`~30–45 mm` open air gap** beneath a tower-level deck (`Z ≈ 85–100 mm`) once the tall blue stock antenna tube (`> 100 mm`) is removed. |
| **M12** | **Stock LiPo battery tray envelope (`+Y` left side)** | `X ≈ +83` to `+248 mm` (`165 mm` long)<br>`50 mm` wide (published) | `3.5"`–`10.0"` (`89–254 mm`) from `#9039` rear face − `6.05 mm`; strap marked `25mm` (flip for `26 mm` hard-case) | Houses Ovonic 2S 7200 mAh hard-case LiPo (`139.5 × 47.5 × 26.0 mm`). Keep the `+Y` side open below `Z ≈ 70 mm` so packs slide out and the front latch (`X ≈ +242–254 mm`) flips open cleanly. |
| **M14** | **BL-2s motor-to-ESC connector** | Right-rear (`−Y`) between ESC & motor | Confirmed visually | Proprietary inline black **3-pin Traxxas Quick-Connect plug** (not bare 3.5 mm bullets; Hobbywing RPM 2-phase tap needs wire taps or adapter leads). |

> **Front Clipless Arch Removed & Camera FOV Check:** The tall black front clipless arch (`#7417` front, ahead of `#9038`) is **now removed** (via the 2 horizontal M3 side screws on the bumper sockets), leaving an unobstructed forward view for the **ELP AR0234 (`112° HFOV / 82° VFOV`)** above the low flat `#7434` foam bumper. Leave the empty front bumper sockets **unused** for the primary deck or camera mount—the bumper is a cantilevered flexible crash structure that vibrates more over bumps than `#9038`, and keeping it decoupled isolates frontal crash loads from the 3D-printed deck and camera.
