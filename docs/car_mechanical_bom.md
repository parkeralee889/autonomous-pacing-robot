# Mechanical & Power Bill of Materials — Traxxas Ford Fiesta ST Rally BL-2s

[Electronics & combined budget](./electronics_bom.md) · Updated December 17, 2026 · USD before tax and shipping

**Core mechanical and power subtotal — ~$406.93** *(ranges $396.93–416.93 using the $55–75 Ovonic two-pack budget).* This buys the Ford Fiesta ST Rally BL-2s (`#74154-4`), two Ovonic 7200 mAh hard-case batteries (with included XT60-to-Traxxas adapters), the RPM sensor and brass heat-set inserts, assuming your existing **SkyRC e3** balance charger, **LiPo safety bag**, **4-in-1 TX16S** and **XT60 connectors**. Stock long-travel oil shocks + included preload clips handle our v1 payload with no aftermarket springs required. Run one battery at a time.

## 1. Core mechanical and power parts

| Part | Direct product page | Buy | Line cost | What to check |
| :--- | :--- | :--- | ---: | :--- |
| **Traxxas Ford Fiesta ST Rally BL-2s AWD** | [Traxxas Official · 74154-4](https://traxxas.com/ford-fiesta-st-rally-bl-2s-74154-4) · [RC Superstore · 74154-4](https://www.rcsuperstore.com/traxxas-ford-fiesta-st-rally-1-10-awd-bl-2s-brushless-rtr-car/) | 1 | $329.95 | Assembled 1/10 AWD Slash 4x4 LCG chassis with Extreme Heavy Duty suspension, long-travel oil shocks, 21 mm clearance, BL-2s 3300 KV motor, separate ESC, steering servo, clipless rally body and TQ radio. Battery and charger sold separately. |
| **Ovonic 2S 7200 mAh 130C hard-case LiPo** | [Ovonic on Amazon · B0D95KXNSJ](https://www.amazon.com/dp/B0D95KXNSJ) | 1 two-pack | ~$65.00 | Choose 7.4 V **XT60** (budget $55–75 for two packs, with a lower Amazon Prime price of $49.99 recorded Dec 19, 2026). Side-exit leads, ~139 × 47.5 × 25–26 mm (flip Traxxas hold-down to 26 mm). Includes free **XT60→TRX adapters** (test during the 30-day ESC warranty before soldering your XT60 male onto the ESC) and standard 3-pin JST-XH balance plugs for your SkyRC e3 (~6 hr charge at 1.2 A). |
| **Hobbywing brushless RPM sensor** | [Hobbywing · 86060041](https://www.hobbywingdirect.com/products/rpm-sensor) · [Active Powersports](https://www.activepowersports.com/hobbywing-rpm-sensor-86060041/) · [Amazon · B014K3U7Q4](https://www.amazon.com/dp/B014K3U7Q4) | 1 | $4.99 | Requires access to two motor phases. The BL-2s has a combined motor plug. Confirm how to connect the sensor and verify its 3.3 V signal level before connecting to a Raspberry Pi 5 GPIO pin. Amazon lists it at ~$11.90 with free shipping (useful when Hobbywing Direct is out of stock). |
| **Okxiri 420-pc brass heat-set threaded inserts (`M2–M6`)** | [Amazon · B0FVS6W7RF](https://www.amazon.com/dp/B0FVS6W7RF) | 1 420-pc kit | $6.99 | Live $6.99 Dec 21, 2026 (`XMKJ1210-LMTQJ`). Knurled brass inserts for PETG 3D-printed bosses/joints (uses `M2`, `M2.5`, `M3` on v1). See [CAD reference specs](./cad_reference_models.md) for exact ODs, lengths, and counts. |

## 2. Backup battery options

The Fiesta ST Rally battery tray measures **165 × 50 × 23 or 26 mm** (foam spacer blocks included in the box). Flip the hold-down bar to the **26 mm** setting for hard-case packs.

| Option | Direct product page | Listed cost | Change to the core list |
| :--- | :--- | ---: | :--- |
| **HOOVO 2S 7200 mAh 120C soft-case XT60** | [HOOVO on Amazon · B0FCS8FSPX](https://www.amazon.com/dp/B0FCS8FSPX) | $59.49 for two | 133.2 × 43.1 × 22.4 mm per pack; fits Fiesta with included foam block, JST-XH fits SkyRC e3. No TRX adapters included (solder XT60 male onto ESC directly). Mechanical subtotal **$401.42**. |
| **Zeee 2S 8000 mAh 100C hard-case (Deans)** | [Zeee on Amazon · B06XY47JPR](https://www.amazon.com/dp/B06XY47JPR) | ~$35–42 (single) | 138 × 47 × 25 mm, max single-pack capacity (+11% runtime), JST-XH fits SkyRC e3. Uses **Deans (T-plug)** instead of XT60 (add a ~$6 TRX-to-Deans adapter; avoid soldering on a live battery). |
| **Traxxas 2S 7600 mAh iD with EZ-Peak Plus** | [RC Superstore · 2970 + 2869X bundle](https://www.rcsuperstore.com/traxxas-ez-peak-plus-lipo-charger-7600mah-7-4v-id-battery-combo-slash-2wd-4x4/) | $154.90 | Drop-in `155 × 45 × 25 mm` Traxxas iD pack + charger (Traxxas iD packs lack a separate JST-XH lead, so they cannot charge on the SkyRC e3). Mechanical subtotal **$496.83**. |

## 3. Optional radio, tools and later upgrades

*(Stock Fiesta ST Rally oil-filled Ultra Shocks + included preload spacer clips handle the ~400 g electronics / ~750–800 g full printed upper-deck payload incl. the ~240 g USB battery pack out of the box — no aftermarket springs or shock oil needed.)*

| Part | Direct product page | Buy | Line cost | Notes |
| :--- | :--- | :--- | ---: | :--- |
| **RadioMaster R86 V2 (compact 4-in-1 receiver)** | [RadioMaster R86 V2](https://radiomasterrc.com/products/r86-receiver) | Optional backup | $9.99 | Smaller 4-in-1 alternative (different protocol) to the core FlySky FS-iA10B in the [electronics BOM](./electronics_bom.md). |
| **TX16S 2.4 GHz ExpressLRS receivers** | [RadioMaster ER4](https://radiomasterrc.com/products/er4-2-4ghz-elrs-pwm-receiver) · [RadioMaster ER6](https://radiomasterrc.com/products/er6-2-4ghz-elrs-pwm-receiver) | Choose one | $14.99 / $24.99 | Only for an ELRS TX16S (your box confirms 4-in-1 `MULTI`, so use the core FS-iA10B in the [electronics BOM](./electronics_bom.md)). |
| **Gens ace iMars Mini 60 W fast/storage charger** | [Gens ace · GEA60WC1](https://www.genstattu.com/gens-ace-imars-mini-g-tech-60w-rc-battery-charger-with-usb-c-power-supply-adapter/) · [Horizon Hobby](https://www.horizonhobby.com/product/imars-mini-2-4s-60w-usb-c-dc-charger-with-65w-power-supply/GEA60WC1.html) | Optional | $35.09 | Optional later upgrade over your 1.2 A SkyRC e3 (~1.5 hr 5 A charging + 3.80 V/cell storage mode). |

## 4. Chassis dimensions and assembly references

**Model 74154-4 (`#7422` LCG tub + `#9038`/`#9039` EHD towers)** · [Official Product Page](https://traxxas.com/ford-fiesta-st-rally-bl-2s-74154-4) · [Owner's Manual (PDF)](https://traxxas.com/media/productattach/C-74154-4/2/74154-4-om-en-r02.pdf) · [Parts List (PDF)](https://traxxas.com/media/productattach/C-74154-4/3/74154-4_parts.pdf) · [Chassis Exploded View (JPG)](https://traxxas.com/media/Traxxas/Mapfile/ExplodeView/10010395/74154-4_Rally_TQi_explodedviews_260106_74154-4-Chassis-Assembly.jpg)

| Specification | Published value |
| :--- | :--- |
| Scale and drivetrain | 1/10, shaft-driven AWD, Slash 4x4 LCG composite tub |
| Length and height (with body) | 535 mm (21.0 in) long, 206 mm (8.1 in) high |
| Front and rear track width | 281 mm (11.0 in) front and rear |
| Wheelbase and center ground clearance | 324 mm (12.8 in) wheelbase, 21 mm (0.82 in) clearance |
| Tire outer diameter and wheel bead | ~108 mm (4.26 in) OD on 2.2"/3.0" 12 mm hex rally wheels |
| Internal gear ratio | 19.69:1 (32-pitch spur/pinion) |
| Weight (no battery) | 2.63 kg (5.8 lbs) bare / 2.77 kg (6.11 lbs) with body |
| Battery tray | 165 mm long × 50 mm wide × 23 or 26 mm high |

Note on compatibility: `74154-4` shares the **lower `#7422` LCG tub** with older Slash 4x4 LCG / `74054-4` Fiesta builds, *but* upgrades to **`#9038`/`#9039` Extreme Heavy Duty shock towers and clipless body mounts** (no vertical body posts). Do not assume legacy MIT RACECAR / F1TENTH upper-deck hole patterns drop straight onto `74154-4`—design the upper deck from direct caliper measurements of the physical `#7422` bosses and `#9038`/`#9039` towers.
