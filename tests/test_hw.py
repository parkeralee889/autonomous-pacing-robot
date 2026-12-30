# [FOR PC TESTING] Automated pytest checks — only runs on your PC, never on the car.
#
# Test scope:
#   Verifies PWM scaling/safety, Linux sysfs file writes, and RPM speed estimation completely
#   hardware-free by substituting `tmp_path` fake `/sys/class/pwm` directories, `MockPWMOutput`,
#   `MockRPMSensor`, and deterministic fake clocks.
"""Hardware-free unit tests for PWM drivers and RPM estimator."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from pacer.config import (
    DEFAULT_CALIBRATION_CONFIG_PATH,
    SteeringCalibration,
    ThrottleCalibration,
    load_calibration_config,
)
from pacer.hw import (
    MPS_TO_MPH,
    ActuatorController,
    MockPWMOutput,
    MockRPMSensor,
    PulseSpeedEstimator,
    SysfsPWMOutput,
    detect_pwm_chip,
    pulses_per_second_to_speed,
    steering_to_pwm_us,
    throttle_to_pwm_us,
)


# [TEST] Verify asymmetric steering interpolation, clamping, and invert=True reversal.
def test_steering_to_pwm_us_scaling_clamp_and_invert() -> None:
    cal = SteeringCalibration(
        pwm_min_us=1000,
        pwm_center_us=1520,
        pwm_max_us=1920,
        invert=False,
        max_steer_deg=25.0,
    )
    assert steering_to_pwm_us(0.0, cal) == 1520
    assert steering_to_pwm_us(-1.0, cal) == 1000
    assert steering_to_pwm_us(1.0, cal) == 1920
    assert steering_to_pwm_us(-0.5, cal) == 1260
    assert steering_to_pwm_us(0.5, cal) == 1720
    assert steering_to_pwm_us(-5.0, cal) == 1000
    assert steering_to_pwm_us(5.0, cal) == 1920

    inv = SteeringCalibration(
        pwm_min_us=1000,
        pwm_center_us=1520,
        pwm_max_us=1920,
        invert=True,
        max_steer_deg=25.0,
    )
    assert steering_to_pwm_us(1.0, inv) == 1000
    assert steering_to_pwm_us(-1.0, inv) == 1920


# [TEST] Verify throttle deadband skip, max forward cap, braking, clamping, and inversion.
def test_throttle_to_pwm_us_deadband_cap_brake_and_invert() -> None:
    cal = ThrottleCalibration(
        pwm_neutral_us=1500,
        pwm_min_forward_us=1540,
        pwm_max_forward_us=1800,
        pwm_brake_us=1400,
        invert=False,
    )
    assert throttle_to_pwm_us(0.0, cal) == 1500
    assert throttle_to_pwm_us(0.5, cal) == 1670
    assert throttle_to_pwm_us(1.0, cal) == 1800
    assert throttle_to_pwm_us(5.0, cal) == 1800
    assert throttle_to_pwm_us(-0.5, cal) == 1450
    assert throttle_to_pwm_us(-1.0, cal) == 1400
    assert throttle_to_pwm_us(-5.0, cal) == 1400

    inv = ThrottleCalibration(
        pwm_neutral_us=1500,
        pwm_min_forward_us=1540,
        pwm_max_forward_us=1800,
        pwm_brake_us=1400,
        invert=True,
    )
    assert throttle_to_pwm_us(0.0, inv) == 1500
    assert throttle_to_pwm_us(1.0, inv) == 1200
    assert throttle_to_pwm_us(-1.0, inv) == 1600


# [TEST] Simulate /sys/class/pwm in tmp_path to verify 4-ch RP1 detection, ns writes, and disable.
def test_detect_pwm_chip_and_sysfs_output(tmp_path: Path) -> None:
    chip0 = tmp_path / "pwmchip0"
    chip0.mkdir()
    (chip0 / "npwm").write_text("2\n", encoding="utf-8")

    chip2 = tmp_path / "pwmchip2"
    chip2.mkdir()
    (chip2 / "npwm").write_text("4\n", encoding="utf-8")
    for ch in (0, 1):
        pwm_dir = chip2 / f"pwm{ch}"
        pwm_dir.mkdir()
        (pwm_dir / "enable").write_text("0\n", encoding="utf-8")
        (pwm_dir / "period").write_text("0\n", encoding="utf-8")
        (pwm_dir / "duty_cycle").write_text("0\n", encoding="utf-8")

    assert detect_pwm_chip(tmp_path) == 2

    out = SysfsPWMOutput(
        channels=(0, 1),
        chip="auto",
        frequency_hz=50,
        initial_pulse_us={0: 1500, 1: 1500},
        sysfs_root=tmp_path,
    )
    with out:
        assert out.resolved_chip == 2
        assert (chip2 / "pwm0" / "period").read_text(encoding="utf-8").strip() == "20000000"
        assert (chip2 / "pwm0" / "duty_cycle").read_text(encoding="utf-8").strip() == "1500000"
        assert (chip2 / "pwm0" / "enable").read_text(encoding="utf-8").strip() == "1"

        out.set_pulse_us(0, 1650)
        assert (chip2 / "pwm0" / "duty_cycle").read_text(encoding="utf-8").strip() == "1650000"
        out.set_pulse_us(1, 3000)  # clamped to 2500 us
        assert (chip2 / "pwm1" / "duty_cycle").read_text(encoding="utf-8").strip() == "2500000"

    assert (chip2 / "pwm0" / "duty_cycle").read_text(encoding="utf-8").strip() == "1500000"
    assert (chip2 / "pwm0" / "enable").read_text(encoding="utf-8").strip() == "0"
    assert (chip2 / "pwm1" / "enable").read_text(encoding="utf-8").strip() == "0"


# [TEST] Confirm ActuatorController scales commands, clamps raw PWM, and auto-neutrals on exit.
def test_actuator_controller_and_mock_pwm() -> None:
    cal = load_calibration_config(DEFAULT_CALIBRATION_CONFIG_PATH)
    mock = MockPWMOutput()

    with ActuatorController(mock, cal) as actuator:
        assert actuator.last_steering_us == cal.steering.pwm_center_us
        assert actuator.last_throttle_us == cal.throttle.pwm_neutral_us

        s_us, t_us = actuator.set_command(0.5, 1.0)
        assert s_us == 1750
        assert t_us == cal.throttle.pwm_max_forward_us
        assert mock.last_pulse_us[cal.pins.steering_pwm_channel] == 1750
        assert mock.last_pulse_us[cal.pins.throttle_pwm_channel] == 1800

        rs, rt = actuator.set_raw_pwm_us(500, 2600)
        assert rs == 800
        assert rt == 2200

    # Auto-neutral on context exit
    assert mock.last_pulse_us[cal.pins.steering_pwm_channel] == cal.steering.pwm_center_us
    assert mock.last_pulse_us[cal.pins.throttle_pwm_channel] == cal.throttle.pwm_neutral_us


# [TEST] Verify RPM/speed/pace math, single-pulse glitch rejection, coast-down decay, and timeout.
def test_pulses_per_second_and_estimator() -> None:
    cal = load_calibration_config(DEFAULT_CALIBRATION_CONFIG_PATH)
    vehicle = cal.vehicle

    # 100 pps with 2 pulses/rev -> 50 motor rps = 3000 motor RPM
    reading = pulses_per_second_to_speed(100.0, vehicle, pulses_total=200, timestamp_s=2.0)
    expected_wheel_rps = 50.0 / vehicle.gear_ratio
    expected_mps = expected_wheel_rps * (math.pi * vehicle.tire_diameter_m)
    assert reading.motor_rpm == pytest.approx(3000.0)
    assert reading.wheel_rpm == pytest.approx(expected_wheel_rps * 60.0)
    assert reading.speed_mps == pytest.approx(expected_mps)
    assert reading.speed_mph == pytest.approx(expected_mps * MPS_TO_MPH)
    assert reading.pace_min_per_mile() == pytest.approx(60.0 / reading.speed_mph)

    # Deterministic fake clock
    fake_now = [10.0]
    est = PulseSpeedEstimator(
        vehicle,
        window_s=0.15,
        zero_timeout_s=0.25,
        clock=lambda: fake_now[0],
    )

    # Empty -> zero
    assert est.read().speed_mps == 0.0
    assert est.read().pace_min_per_mile() is None

    # Single stray pulse does not spike speed
    est.record_pulse(10.0)
    assert est.read(10.0).speed_mps == 0.0

    # Regular 100 Hz pulses (every 0.01 s) -> 100 pps
    for i in range(1, 11):
        est.record_pulse(10.0 + i * 0.01)
    r = est.read(10.10)
    assert r.pulses_total == 11
    assert r.pulses_per_second == pytest.approx(100.0)

    # Decays smoothly as silence grows after the last pulse (50 ms gap -> max 20 pps)
    assert est.read(10.15).pulses_per_second == pytest.approx(20.0)

    # Timeout resets speed back to zero
    assert est.read(10.50).speed_mps == 0.0


# [TEST] Confirm kernel tick timestamps and monotonic wall clock can live on different epochs.
def test_estimator_uses_hardware_timestamps_across_clock_epochs() -> None:
    cal = load_calibration_config(DEFAULT_CALIBRATION_CONFIG_PATH)
    est = PulseSpeedEstimator(
        cal.vehicle,
        window_s=0.15,
        zero_timeout_s=0.25,
    )

    # 11 pulses spaced 10 ms apart on a different clock epoch, delivered bunched together
    for i in range(11):
        est.record_pulse(1_700_000_000.0 + i * 0.01, seen_at_s=50.10)

    assert est.read(50.10).pulses_per_second == pytest.approx(100.0)
    assert est.read(50.15).pulses_per_second == pytest.approx(20.0)
    assert est.read(50.50).speed_mps == 0.0


# [TEST] Confirm MockRPMSensor steady-speed mode advances pulse count and calculates exact pace.
def test_mock_rpm_sensor_steady_mode() -> None:
    cal = load_calibration_config(DEFAULT_CALIBRATION_CONFIG_PATH)
    now = [0.0]
    sensor = MockRPMSensor(cal.vehicle, zero_timeout_s=0.25, clock=lambda: now[0])

    with sensor:
        sensor.set_speed_mph(10.0)
        r0 = sensor.read()
        assert r0.speed_mph == pytest.approx(10.0)

        now[0] = 1.0
        r1 = sensor.read()
        assert r1.speed_mph == pytest.approx(10.0)
        assert r1.pulses_total > 0
        assert r1.pace_min_per_mile() == pytest.approx(6.0)
