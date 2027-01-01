# [FOR PC TESTING] Automated pytest checks — only runs on your PC, never on the car.
#
# Test scope:
#   Verifies CH6 RC PWM switch decoding (`PulseWidthSwitchEstimator`, `MockRCSwitch`) and
#   the switch-controlled recording daemon (`RecordSwitchDaemon`) end-to-end without Pi hardware.
"""Hardware-free unit tests for TX16S CH6 RC switch decoder and recording daemon."""

from __future__ import annotations

import csv
import json
import threading
import time
from pathlib import Path

import pytest

from pacer.camera import SyntheticTrackCamera
from pacer.config import (
    DEFAULT_CALIBRATION_CONFIG_PATH,
    DEFAULT_ROBOT_CONFIG_PATH,
    RecordSwitchCalibration,
    load_config,
)
from pacer.hw import MockRCSwitch, MockRPMSensor, PulseWidthSwitchEstimator
from pacer.record_daemon import ActivityLED, RecordSwitchDaemon
from pacer.recorder import SessionRecorder, make_rpm_telemetry_fn


# [TEST] Verify SC switch transitions: 988 OFF -> 1500 ON -> 2012 overshoot stays ON -> 988 OFF.
def test_switch_estimator_sc_transitions_overshoot_hysteresis_and_timeout() -> None:
    cal = RecordSwitchCalibration(
        pwm_min_valid_us=800,
        pwm_off_threshold_us=1200,
        pwm_on_threshold_us=1300,
        pwm_max_valid_us=2200,
        confirm_pulses=3,
        signal_timeout_s=0.5,
    )
    now = [10.0]
    est = PulseWidthSwitchEstimator(cal, clock=lambda: now[0])

    # Before any pulses arrive -> no signal, inactive
    r0 = est.read()
    assert r0.active is False
    assert r0.signal_present is False
    assert r0.pulse_us is None

    # SC UP (~988 us) -> signal OK, IDLE
    for i in range(3):
        est.record_pulse_width_us(988.0, seen_at_s=10.0 + i * 0.02)
    now[0] = 10.06
    r1 = est.read()
    assert r1.signal_present is True
    assert r1.active is False
    assert r1.pulse_us == pytest.approx(988.0)

    # Flip SC to MID (~1500 us): requires 3 consecutive pulses before turning ON
    est.record_pulse_width_us(1500.0, seen_at_s=10.08)
    est.record_pulse_width_us(1500.0, seen_at_s=10.10)
    now[0] = 10.10
    assert est.read().active is False
    est.record_pulse_width_us(1500.0, seen_at_s=10.12)
    now[0] = 10.12
    assert est.read().active is True

    # Overshoot SC DOWN (~2012 us): keeps recording seamlessly
    for i in range(4):
        est.record_pulse_width_us(2012.0, seen_at_s=10.14 + i * 0.02)
    now[0] = 10.22
    r_over = est.read()
    assert r_over.active is True
    assert r_over.pulse_us == pytest.approx(2012.0)

    # Hysteresis band (1250 us) holds ON without chattering
    for i in range(4):
        est.record_pulse_width_us(1250.0, seen_at_s=10.24 + i * 0.02)
    now[0] = 10.32
    assert est.read().active is True

    # Out-of-range noise spikes are rejected and do not turn switch OFF
    est.record_pulse_width_us(120.0, seen_at_s=10.34)
    est.record_pulse_width_us(4500.0, seen_at_s=10.36)
    now[0] = 10.36
    r_noise = est.read()
    assert r_noise.active is True
    assert r_noise.rejected_pulses == 2

    # Return SC to UP (~988 us): stops cleanly after 3 confirmed pulses
    est.record_pulse_width_us(988.0, seen_at_s=10.38)
    est.record_pulse_width_us(988.0, seen_at_s=10.40)
    assert est.read(10.40).active is True
    est.record_pulse_width_us(988.0, seen_at_s=10.42)
    assert est.read(10.42).active is False

    # Turn ON again, then lose RC signal beyond timeout -> forces OFF + signal_present=False
    for i in range(3):
        est.record_pulse_width_us(1500.0, seen_at_s=10.50 + i * 0.02)
    assert est.read(10.56).active is True
    r_lost = est.read(11.20)
    assert r_lost.active is False
    assert r_lost.signal_present is False
    assert r_lost.pulse_us is None


# [TEST] Verify rising/falling nanosecond GPIO edge timestamps decode accurate pulse widths.
def test_switch_estimator_edge_timestamps() -> None:
    cal = RecordSwitchCalibration(
        pwm_min_valid_us=800,
        pwm_off_threshold_us=1200,
        pwm_on_threshold_us=1300,
        pwm_max_valid_us=2200,
        confirm_pulses=2,
        signal_timeout_s=0.5,
    )
    est = PulseWidthSwitchEstimator(cal)

    # Leading falling edge without rising edge is safely ignored
    est.record_edge(0, 1_000_000, seen_at_s=5.0)
    assert est.read(5.0).signal_present is False

    # Two 1500 us pulses (1_500_000 ns) -> ON
    est.record_edge(1, 10_000_000, seen_at_s=5.02)
    est.record_edge(0, 11_500_000, seen_at_s=5.02)
    est.record_edge(1, 30_000_000, seen_at_s=5.04)
    est.record_edge(0, 31_500_000, seen_at_s=5.04)
    r = est.read(5.05)
    assert r.signal_present is True
    assert r.active is True
    assert r.pulse_us == pytest.approx(1500.0)


# [TEST] Verify SessionRecorder stops via stop_requested and logs numeric RPM/speed_mps.
def test_recorder_stop_requested_and_rpm_telemetry(tmp_path: Path) -> None:
    app_cfg = load_config(DEFAULT_ROBOT_CONFIG_PATH, DEFAULT_CALIBRATION_CONFIG_PATH)
    cam = SyntheticTrackCamera(width=320, height=180, fps=30.0)
    rpm = MockRPMSensor(app_cfg.calibration.vehicle)

    frames_seen = [0]

    def _stop_after_five() -> bool:
        return frames_seen[0] >= 5

    with rpm:
        rpm.set_speed_mph(10.0)
        base_telemetry = make_rpm_telemetry_fn(rpm)

        def _counting_telemetry() -> dict[str, float | int | str]:
            frames_seen[0] += 1
            return base_telemetry()

        recorder = SessionRecorder(cam, app_cfg, output_dir=tmp_path / "sessions", label="rc")
        session_dir = recorder.run(
            telemetry_fn=_counting_telemetry,
            stop_requested=_stop_after_five,
        )

    csv_path = session_dir / "frames.csv"
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 5
    for row in rows:
        assert float(row["rpm"]) > 0.0
        assert float(row["speed_mps"]) == pytest.approx(10.0 / 2.2369362920544, rel=1e-3)


# [TEST] Verify RecordSwitchDaemon startup arming guard, SC recording/overshoot, and clean save.
def test_record_switch_daemon_arm_record_overshoot_and_stop(tmp_path: Path) -> None:
    app_cfg = load_config(DEFAULT_ROBOT_CONFIG_PATH, DEFAULT_CALIBRATION_CONFIG_PATH)
    rc_switch = MockRCSwitch(app_cfg.calibration.record_switch)
    rpm_sensor = MockRPMSensor(app_cfg.calibration.vehicle)
    rpm_sensor.set_speed_mph(6.0)

    # Fake sysfs LED directory to verify LED toggles cleanly during recording
    led_dir = tmp_path / "led"
    led_dir.mkdir()
    (led_dir / "trigger").write_text("none [mmc0] timer\n", encoding="utf-8")
    (led_dir / "brightness").write_text("0\n", encoding="utf-8")

    # Pre-load switch as ON at boot so we verify startup arming guard ignores it until OFF once
    rc_switch.set_pulse_us(1500.0)

    daemon = RecordSwitchDaemon(
        app_cfg,
        rc_switch,
        lambda: SyntheticTrackCamera(width=320, height=180, fps=30.0),
        rpm_sensor=rpm_sensor,
        output_dir=tmp_path / "sessions",
        label="rc",
        poll_interval_s=0.01,
        require_off_before_arm=True,
        led=ActivityLED(led_dir=led_dir, enabled=True),
    )

    def _drive_switch() -> None:
        # Hold ON briefly at startup -> daemon must NOT start recording yet
        for _ in range(5):
            rc_switch.set_pulse_us(1500.0)
            time.sleep(0.02)
        assert len(daemon.completed_sessions) == 0

        # Flip SC UP (988 us) to arm
        rc_switch.set_pulse_us(988.0)
        time.sleep(0.04)

        # Flip SC MID (1500 us) to start recording, then overshoot to SC DOWN (2012 us)
        for _ in range(5):
            rc_switch.set_pulse_us(1500.0)
            time.sleep(0.03)
        for _ in range(5):
            rc_switch.set_pulse_us(2012.0)
            time.sleep(0.03)

        # Flip SC back UP (988 us) to stop and finalize cleanly
        rc_switch.set_pulse_us(988.0)

    driver = threading.Thread(target=_drive_switch, daemon=True)
    driver.start()
    sessions = daemon.run(max_sessions=1)
    driver.join(timeout=5.0)

    assert len(sessions) == 1
    session_dir = sessions[0]
    assert session_dir.name.endswith("_rc")

    meta = json.loads((session_dir / "session.json").read_text(encoding="utf-8"))
    assert meta["frame_count"] >= 2
    assert (session_dir / f"video.{app_cfg.robot.recorder.video_format}").stat().st_size > 0

    with (session_dir / "frames.csv").open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == meta["frame_count"]
    assert float(rows[0]["rpm"]) > 0.0
    assert float(rows[0]["speed_mps"]) > 0.0

    # LED trigger restored back to mmc0 after recording finished
    assert (led_dir / "trigger").read_text(encoding="utf-8").strip() == "mmc0"
