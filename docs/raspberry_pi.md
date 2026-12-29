# Raspberry Pi software plan

For v1, the runner will set a pace on a web page hosted by the Pi 5 over its own Wi-Fi hotspot. The Pi will steer the car to straddle a single painted lane stripe (default: the Lane 1/2 divider stripe) and adjust the throttle to hold that pace.

**Current status** — Raspberry Pi OS Desktop, SSH, and the system Python libraries are working. The USB camera passed its first test. We still need to clone the project onto the Pi and create its Python virtual environment (`.venv`).

## How the car will drive

The Python program in `src/pacer/` will make two decisions as the car moves.

| Decision | Input | How the Pi will calculate the command |
| --- | --- | --- |
| Which way to steer? | Forward camera frames | Run the point-prediction ML model to find where the target lane stripe crosses fixed image rows, drop low-confidence rows, fit a smooth curve in ground coordinates, and use Pure Pursuit to steer toward a point ahead on that stripe. Look farther ahead as speed increases. |
| How much throttle? | Target pace from the phone and motor RPM from the sensor | Convert the entered pace directly to a constant target ground speed (no lane-length scaling or curve speed changes in v1). Estimate actual speed from motor RPM using the car's gear ratio and tire size, then increase or decrease throttle to close the gap. *(Optional future optimization: fine-tune the conversion over a known track distance.)* |

The Pi will send both commands to a hardware switch. The driver can switch steering and throttle back to the RC transmitter even if the Python program freezes. See the [wiring diagram and takeover checks](./electronics_bom.md#4-system-wiring-and-safety-overview).

## What to build first

1. **Record a manual lap.** Save camera footage on the Pi in `data/`. Replay it on the Windows PC and draw the detected stripe points and steering target over the video.
2. **Train and deploy the ML lane detector.** Train the lane model on the PC, test its overlays on the recorded video, and export it to `models/` for the Pi. The target on the Pi is 60 frames per second.
3. **Test steering and pacing.** Check manual takeover before driving autonomously. Save steering center, neutral throttle, and the RPM conversion in `config/calibration.yaml`. Tune steering lookahead and speed response in `config/robot.yaml`.

See the [project roadmap](../PLAN.md#7-build-roadmap--milestones) for the full build sequence.

## How signals move through the car

```mermaid
flowchart TD
    Camera["USB camera"] --> Lines
    Phone["Phone on Pi Wi-Fi"] -->|Target pace| Pace
    Sensor["Motor RPM sensor"] -->|Measured RPM| Pace

    subgraph Pi["Raspberry Pi 5"]
        Lines["Predict stripe row points (ML)"] --> Path["Fit stripe curve (ground plane)"]
        Path --> Steer["Pure Pursuit steering"]
        Pace["Compare actual and target speed"]
    end

    Steer -->|Steering| Switch["Hardware switch"]
    Pace -->|Throttle| Switch
    Radio["RC receiver"] -->|Manual commands and mode selection| Switch
    Switch --> Servo["Steering servo"]
    Switch --> ESC["Motor controller"]
    ESC --> Motor["Motor"]
    Motor --> Sensor
```
