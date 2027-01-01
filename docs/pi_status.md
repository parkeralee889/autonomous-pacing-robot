# Pi Status

> Live tracker of what is installed, configured, and verified on the Raspberry Pi 5 (`parker@pacer`). Keep this file updated after Pi setup or bench-test milestones so future sessions have accurate state.

See [Raspberry Pi software plan](./raspberry_pi.md) for the software architecture and [electronics BOM](./electronics_bom.md) / [wiring diagram](./wiring_diagram.png) for hardware connections.

---

## 1. Host & OS Environment

| Item | Current State |
| :--- | :--- |
| **Board** | Raspberry Pi 5 (8 GB) |
| **Hostname / User** | `pacer` / `parker` (`parker@pacer`) |
| **OS** | Raspberry Pi OS Desktop (Debian 13 **Trixie**, `aarch64`) |
| **Remote Access** | SSH + Raspberry Pi Connect (Remote Shell / Screen Sharing) |
| **System Python** | Python `3.13.5` |

---

## 2. Installed OS Packages (`apt`)

| Package | Installed Version | Purpose |
| :--- | :--- | :--- |
| `git` | `1:2.47.3-0+deb13u1` | Repo sync |
| `python3-venv` | `3.13.5-1` | Local `.venv` creation |
| `python3-lgpio` | `0.2.2-1~rpt1+trixie` | Pi 5 GPIO rising-edge interrupts for Hobbywing RPM sensor |
| `v4l-utils` | `1.30.1-1` | USB camera inspection |

---

## 3. Repository & Python Environment

| Item | Current State |
| :--- | :--- |
| **Repo Path** | `~/autonomous-pacing-robot` (cloned from `origin/main`) |
| **Virtual Env** | `~/autonomous-pacing-robot/.venv` (created with `--system-site-packages` so `lgpio` is accessible) |
| **Installed Extras** | Editable install `pip install -e ".[pi]"` (`numpy`, `opencv-python`, `PyYAML`, `onnxruntime`, `fastapi`, `uvicorn`; no PyTorch) |
| **Import Smoke Test** | Passed (`lgpio`, `cv2`, `onnxruntime`, `pacer` all import cleanly) |

---

## 4. Hardware Overlays & Interfaces

| Interface | Config / State | Status |
| :--- | :--- | :--- |
| **Hardware PWM (`GPIO12`, `GPIO13`)** | `/boot/firmware/config.txt` includes `dtoverlay=pwm-2chan,pin=12,func=4,pin2=13,func2=4` | Verified (`pinctrl get 12,13` shows `a0`: `PWM0_CHAN0`, `PWM0_CHAN1`) |
| **Sysfs PWM Chips** | `pwmchip0` = `1f00098000.pwm` (`PWM0`, GPIO 12/13, `npwm: 4`) · `pwmchip1` = `1f0009c000.pwm` (`PWM1`, fan, `npwm: 4`) · `export` is `root:gpio` (`--w--w----`) | Verified (`pwm_chip: "auto"` selects `pwmchip0` correctly; non-root `gpio` group writable) |
| **CH6 Record Switch (`GPIO 27` / Pin 13)** | FlySky FS-iA10B `CH6` Top Pin (`S`) via inline `2 kΩ` resistor (`SC`: `~988 µs` OFF, `~1500 µs` / `~2012 µs` ON) · See [ch6_record_switch_wiring.png](./ch6_record_switch_wiring.png) | Software ready (`pi/pacer-record-daemon.service`); bench test pending on Pi |
| **Wi-Fi Hotspot / udev** | Not yet configured (`pi/pacer-record-daemon.service` added for boot-time CH6 recording) | Pending (Phase 2/3) |

---

## 5. Bench Hardware Verification Checklist

- [x] Raspberry Pi OS Desktop, SSH, and Pi Connect working
- [x] Repo cloned (`~/autonomous-pacing-robot`) and `.venv` (`[pi]` extras) verified
- [x] Hardware PWM overlay enabled on `GPIO12` / `GPIO13`
- [x] Confirm `pwmchip0` vs `pwmchip1` mapping and `export` permissions (`pwmchip0` = `1f00098000.pwm`, `root:gpio` writable)
- [x] No-wiring `LgpioRPMSensor` driver smoke test (`scripts/bench_rpm.py --duration 2` passed on GPIO 17)
- [x] No-wiring `SysfsPWMOutput` driver smoke test (`scripts/bench_pwm.py --mode neutral --duration 2` passed on `pwmchip0`, non-root)
- [x] ELP AR0234 USB camera FPS benchmark (`scripts/bench_camera_fps.py`) & session recorder test (`scripts/record_session.py`)
- [ ] Power-off multimeter continuity & rail isolation check (Pi `5V` vs Pololu `VM`, `VS` open, common `GND`) *(wired per diagram; powered on cleanly)*
- [x] Pololu #2806 3.3 V PWM bench check (`scripts/bench_pwm.py`, steering sweep + TX16S `CH5` override + failsafe, wheels off ground)
- [x] Hobbywing 86060041 RPM sensor 3.3 V bench check (`scripts/bench_rpm.py`, wheels off ground)
- [x] Final electronics mounting on 3D-printed top deck
- [ ] TX16S `CH6` (`SC`) record switch bench check (`scripts/bench_rc_switch.py` on GPIO 27 via 2 kΩ resistor) & enable `pi/pacer-record-daemon.service` on Pi 5
