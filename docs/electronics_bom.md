# Electronics & Compute Bill of Materials — Autonomous Pacing Robot (v1)

[Mechanical & power BOM](./car_mechanical_bom.md) · US listings checked December 12, 2026 · USD before tax and shipping

## Combined v1 budget

| Subsystem | Estimate | Included |
| :--- | ---: | :--- |
| Mechanical and power | ~$406.93 | Ford Fiesta ST Rally BL-2s (`74154-4`), Ovonic 7200 mAh hard-case two-pack (est. $65, w/ XT60→TRX adapters), RPM sensor and brass heat-set inserts (using existing SkyRC e3 charger, LiPo bag and XT60 connectors) |
| Electronics and compute | $292.33 | All 10 lines in section 1, including receiver, cables and M2 × 6.6 mm camera dampers |
| **Combined v1** | **~$699.26** | Ranges ~$689–709 depending on live Amazon price of the Ovonic two-pack ($55–75; $684.25 at live $49.99 Prime Dec 19, 2026). Holds under $700 at the midpoint ($699.26) and live Ovonic price, exceeding $700 by $9.26 at the $75 upper bound. Assumes an existing 4-in-1 TX16S, SkyRC e3 charger, LiPo bag and XT60 plug. Excludes tools, optional upgrades and other fabrication supplies. |

**CSI camera fallback option.** The core estimate uses the in-stock ELP AR0234 110° USB camera ($79.99 on Amazon). Switching to the complete Raspberry Pi IMX296 CSI camera setup in section 2 ($100.70, +$20.71) brings the combined total to **~$719.97** at the $65 Ovonic estimate (ranging ~$710–730 with $55–75 two-pack pricing).

## 1. Core electronics and compute

| Part | Direct product page | Buy | Line cost | What to check |
| :--- | :--- | :--- | ---: | :--- |
| **Raspberry Pi 5, 2 GB** | [CanaKit · PI5-2GB](https://www.canakit.com/raspberry-pi-5-2gb.html?cid=USD) · [Adafruit · 6007](https://www.adafruit.com/product/6007) | 1 | $77.50 | Select **2 GB Board Only** at CanaKit. Adafruit listed the same capacity at $90. Benchmark the target 60 FPS pipeline on the assembled robot. |
| **Raspberry Pi 5 Active Cooler** | [CanaKit · RSP-ACTIVE-COOLER](https://www.canakit.com/raspberry-pi-5-active-cooler.html?cid=USD) · [PiShop · SC1148](https://www.pishop.us/product/raspberry-pi-active-cooler/) · [Amazon · B0CLXZBR5P](https://www.amazon.com/dp/B0CLXZBR5P) | 1 | $11.95 | Official heatsink and PWM blower for the Pi 5. Leave air clearance above it. Amazon lists the official SC1148 at $11.95 Prime (Sold & Shipped by Amazon.com). |
| **SanDisk Extreme 64 GB microSDXC** | [Samy’s Camera · SDSQXH9-064G-GZ6MA](https://www.samys.com/p/MicroSD-Memory-Cards/SDSQXH9-064G-GZ6MA/SanDisk-64GB-Extreme-UHS-I-microSDXC-Memory-Card/278818.html) · [Amazon · B09X7C7LL1](https://www.amazon.com/dp/B09X7C7LL1) | 1 | $28.99 | UHS-I, U3, V30, A2. For Raspberry Pi OS and recorded training clips. Amazon lists SDSQXAH-064G-GN6MA at ~$29.16 Prime via 3P seller (verify genuine card). |
| **ELP AR0234 110° color global-shutter USB camera** | [Amazon · B0C3C5P44Y](https://www.amazon.com/dp/B0C3C5P44Y) · [ELP Official · USBGS1200P01-H110](https://www.elpcctv.com/elp-1200p-90fps-ar0234-sensor-global-shutter-usb-camera-with-m12-no-distortion-112-degrees-lens-p-733.html) | 1 | $79.99 | Select **110degree No Distortion Lens** (`ELP-USBGS1200P01-H110`, 1/2.6" AR0234, 90 FPS MJPG at 1920 × 1200 / 1080p, 160–190 mA USB 2.0 UVC, 1 m cable, 38 × 38 mm PCB, fixed-focus M12 lens). |
| **Pololu 4-channel RC servo multiplexer, assembled** | [Pololu · 2806](https://www.pololu.com/product/2806) | 1 | $19.95 | Choose the assembled version with pins. Check the shipping date as Pololu accepts backorders. Test manual takeover and receiver signal loss separately. |
| **FlySky FS-iA10B PWM receiver** | [Amazon · B0972QDC1B](https://www.amazon.com/dp/B0972QDC1B) | 1 | $22.99 | Ten channels, AFHDS 2A, dual 150 mm antennas. Assumes a **4-in-1 MULTI** TX16S. For ELRS or smaller 4-in-1 receivers, see the [mechanical BOM](./car_mechanical_bom.md). Mount on the 3D-printed top deck (wider than the stock Traxxas receiver box). |
| **Anker Zolo 10K power bank** | [Anker · A1688](https://www.anker.com/products/a1688) · [Output specs](https://service.anker.com/product-description/a08J1000000XpdWIAS?recordId=a08J1000000XpdWIAS) · [Amazon · B0CZ9LV3H2](https://www.amazon.com/dp/B0CZ9LV3H2) | 1 | $29.99 | **Substitute** for the PowerCore Slim 10000 PD. Built-in USB-C lead, 5 V / 3 A output ($29.99 Prime via AnkerDirect). See the Pi power limit below. |
| **BenchCraft 100 mm servo leads** | [Motion RC · BCT5076-022](https://motionrc.com/products/benchcraft-100mm-4-male-to-male-servo-leads-5-pack-bct5076-022) · [Amazon · OliYin B071S8Q195 (20-pk)](https://www.amazon.com/dp/B071S8Q195) | 1 five-pack | $1.99 | Three leads connect steering, throttle and mode from the receiver to the mux. Both ends need sockets for header pins. Motion RC calls these male-to-male. Amazon OliYin 20-pack ($8.98 Prime, identical 3-pin recessed JR sockets on both ends) avoids separate hobby-shop shipping. |
| **ELEGOO Dupont jumper assortment** | [Quality RC Parts · 120 pieces](https://qualityrcparts.com/product/elegoo-dupont-jumper-wire-set-120-piece-m-f-m-m-f-f-20cm-multicolored-for-arduino-and-breadboard/) · [Amazon · B01EV70C78](https://www.amazon.com/dp/B01EV70C78) | 1 set | $11.99 | 20 cm pin-to-pin, pin-to-socket and socket-to-socket jumpers for prototyping. Official Amazon listing ($6.28 Prime) is cheaper than Quality RC Parts. |
| **M2 × 6.6 mm silicone FPV vibration dampers (24-pack)** | [Amazon · B0G4M881V9](https://www.amazon.com/dp/B0G4M881V9) · [GetFPV · 4-pack ($3.99)](https://www.getfpv.com/m2-flight-controller-vibration-dampeners-4-pack.html) | 1 24-pack | $6.99 | M2 (2 mm bore) × 6.6 mm height silicone anti-vibration balls for soft-mounting the 38 × 38 mm ELP camera on the 3D-printed A-frame mast. |

**Pi power limit.** [Raspberry Pi’s power guidance](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html) specifies a shared **600 mA** downstream USB budget by default with a 3 A supply. The Pi 5 supports 1.6 A downstream with a suitable 5 V / 5 A supply. Test the camera under load (and verify Pi 5 3.3 V PWM logic levels into the Pololu #2806 mux on the bench) before relying on the power bank.

## 2. Alternatives and replacement parts

These replace core lines. For the CSI camera, buy all three camera items together.

| Alternative | Direct product page | Cost | Notes |
| :--- | :--- | ---: | :--- |
| **Raspberry Pi Global Shutter Camera** | [SparkFun · SEN-21803](https://www.sparkfun.com/raspberry-pi-global-shutter-camera.html) | $63.75 | IMX296 color sensor. Replaces the USB camera and requires the next two items. |
| **6 mm wide-angle CS lens** | [PiShop · 877-1](https://www.pishop.us/product/6mm-wide-angle-lens-for-raspberry-pi-hq-camera-cs/) | $34.00 | CS-mount lens for the Raspberry Pi camera. |
| **200 mm camera cable** | [PiShop · Standard to Mini V2](https://www.pishop.us/product/raspberry-pi-camera-cable-standard-mini-200mm-v2/) | $2.95 | 15-pin camera end to 22-pin Pi 5 end. Complete CSI camera setup **$100.70**. |
| **Raspberry Pi 5, 4 GB** | [CanaKit · PI5-4GB](https://www.canakit.com/raspberry-pi-5-4gb.html?cid=USD) | $110.00 | Select Board Only. Adds $32.50 over the 2 GB board. |
| **Original Anker PowerCore Slim 10000 PD** | [B&H · A1231011](https://www.bhphotovideo.com/c/product/1567075-REG/anker_a1231011_powercore_slim_10000mah_portable.html/overview) | Unavailable | Model reference only. B&H lists this version as no longer available. The core total uses the Zolo. |
| **Single-battery Pi power option** | [Pololu D24V50F5 · 2851](https://www.pololu.com/product/2851) · [Gens ace XT60 splitter · GEAX6M2X6F](https://www.genstattu.com/gens-ace-xt60-male-to-2x-xt60-female-adapter-awg-14-150mm/) | $32.95 + $3.99 | For an XT60 pack. Requires additional wiring and a suitable Pi power connection. The bare regulator does not negotiate USB-C power. Verify dropout and temperature at the intended load. |
| **Alternative servo leads, 150 mm** | [Pololu · 779](https://www.pololu.com/product/779) | $3.66 each | Pololu calls the socket-to-socket leads female-to-female. Three separate leads cost $10.98. |

## 3. Optional and future upgrades

| Part | Direct product page | Cost | Purpose |
| :--- | :--- | ---: | :--- |
| **Seeed Studio XIAO ESP32-S3 + Wio-SX1262 kit** | [Seeed · 102010611](https://www.seeedstudio.com/Wio-SX1262-with-XIAO-ESP32S3-p-5982.html) | $10.90 | Optional v2 robot-side USB LoRa radio for long-range phone communication only (not used in v1; all car wiring goes through the Pi 5). |
| **Short USB data cable** | [Adafruit · 4472](https://www.adafruit.com/product/4472) | $2.95 | 6 in / 15 cm USB-A to USB-C cable for connecting the optional v2 XIAO LoRa module to the Pi 5. |
| **XIAO ESP32-S3 with headers (no LoRa)** | [Seeed · 102010634](https://www.seeedstudio.com/Seeed-Studio-XIAO-ESP32S3-Pre-Soldered-p-6334.html) | $8.49 | Optional standalone pre-soldered ESP32-S3 (omits Wio-SX1262 LoRa) if a separate auxiliary MCU is ever wanted later. |
| **Second XIAO ESP32-S3 + Wio-SX1262 with case** | [Seeed · 113110064](https://www.seeedstudio.com/XIAO-ESP32S3-for-Meshtastic-LoRa-with-3D-Printed-Enclosure-p-6314.html) | $17.90 | Companion phone-side dongle for the optional v2 LoRa phone bridge. Phone integration requires software. |
| **Raspberry Pi AI HAT+ 13 TOPS** | [PiShop · SC1676](https://www.pishop.us/product/raspberry-pi-ai-hat-13-tops/) | $76.95 | Hailo-8L version for a later compute upgrade. |

## 4. System wiring and safety overview

The diagram shows the planned signal paths. Confirm pin assignments, power rails and connector fit on the bench. With the drive wheels clear, verify manual control, controller failure and radio loss before track use.

```mermaid
flowchart TD
    subgraph Override["Safety Override & RC Drivetrain"]
        TX["RadioMaster TX16S (MULTI / AFHDS 2A)"]
        RX["FlySky FS-iA10B Rx (Ch1 Steer, Ch2 Throttle, Ch5 Mode)"]
        MUX["Pololu #2806 4-Ch RC Servo Multiplexer"]
        SERVO["Traxxas Steering Servo"]
        ESC["Traxxas BL-2s ESC (Internal BEC powers Servo, Mux, Rx)"]
        MOTOR["BL-2s Brushless Motor"]
        LIPO["2S 7200 mAh Hard-Case LiPo (Ovonic)"]

        TX -->|"2.4 GHz RF"| RX
        RX -->|"3-pin PWM leads (Ch1, Ch2, Ch5/SEL)"| MUX
        MUX -->|"Ch1 PWM"| SERVO
        MUX -->|"Ch2 PWM"| ESC
        LIPO -->|"XT60 to TRX adapter (or soldered XT60)"| ESC
        ESC -->|"3-phase motor power"| MOTOR
    end

    subgraph Autonomy["Autonomy Compute & Sensors (v1 — Pi 5 Direct)"]
        BANK["Anker Zolo A1688 Power Bank"]
        PI["Raspberry Pi 5 (2 GB + Active Cooler)"]
        CAM["ELP AR0234 110° RGB Global-Shutter Camera"]
        RPM["Hobbywing RPM Sensor (86060041)"]

        BANK -->|"USB-C Power (5 V / 3 A)"| PI
        CAM -->|"USB 2.0 UVC"| PI
        PI -->|"3.3 V + GND (GPIO Header)"| RPM
        RPM -->|"RPM Pulse Signal (3.3 V GPIO)"| PI
    end

    MOTOR -.->|"2-phase wire tap"| RPM
    PI -->|"Hardware PWM (Ch1/Ch2 + GND only)"| MUX
```
