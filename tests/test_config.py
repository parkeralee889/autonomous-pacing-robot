# [FOR PC TESTING] Automated pytest checks — only runs on your PC, never on the car.
#
# Test scope:
#   Verifies `pacer.config` loads the real default YAML files and rejects invalid edits.
#   Uses pytest's `tmp_path` fixture so negative tests write temporary broken YAML files
#   without ever touching `config/robot.yaml` or `config/calibration.yaml`.
"""Tests for YAML configuration loading and validation."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from pacer.config import (
    DEFAULT_CALIBRATION_CONFIG_PATH,
    DEFAULT_ROBOT_CONFIG_PATH,
    load_calibration_config,
    load_config,
    load_robot_config,
)


# [TEST] Default config/robot.yaml and config/calibration.yaml load cleanly and serialize to dict.
def test_load_default_configs() -> None:
    app_cfg = load_config(DEFAULT_ROBOT_CONFIG_PATH, DEFAULT_CALIBRATION_CONFIG_PATH)

    assert app_cfg.calibration.vehicle.wheelbase_m == pytest.approx(0.324)
    assert app_cfg.calibration.vehicle.tire_diameter_m == pytest.approx(0.108)
    assert app_cfg.calibration.vehicle.gear_ratio == pytest.approx(19.69)
    assert app_cfg.calibration.camera.pitch_down_deg == pytest.approx(12.0)
    assert app_cfg.calibration.steering.pwm_center_us == 1500
    assert app_cfg.calibration.throttle.pwm_neutral_us == 1500
    assert app_cfg.calibration.pins.pwm_chip == "auto"
    assert app_cfg.calibration.pins.pwm_frequency_hz == 50
    assert app_cfg.calibration.pins.steering_pwm_channel == 0
    assert app_cfg.calibration.pins.throttle_pwm_channel == 1
    assert app_cfg.calibration.pins.rpm_gpio_pin == 17
    assert app_cfg.calibration.pins.record_switch_gpio_pin == 27
    assert app_cfg.calibration.record_switch.pwm_off_threshold_us == 1200
    assert app_cfg.calibration.record_switch.pwm_on_threshold_us == 1300
    assert app_cfg.calibration.record_switch.confirm_pulses == 3

    assert app_cfg.robot.camera.fourcc == "MJPG"
    assert app_cfg.robot.camera.target_fps == 90
    assert app_cfg.robot.camera.use_latest_frame_thread is True
    assert app_cfg.robot.camera.power_line_frequency == "disabled"
    assert app_cfg.robot.preprocess.crop_top_fraction == pytest.approx(0.35)
    assert app_cfg.robot.preprocess.output_width == 320
    assert app_cfg.robot.preprocess.output_height == 180
    assert app_cfg.robot.preprocess.color_format == "RGB"
    assert app_cfg.robot.perception.num_row_anchors == 18
    assert app_cfg.robot.control.loop_fps == 60

    snapshot = app_cfg.to_dict()
    assert "robot" in snapshot and "calibration" in snapshot


# [TEST] Missing YAML file paths fail clearly with FileNotFoundError.
def test_missing_config_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_robot_config(tmp_path / "does_not_exist.yaml")
    with pytest.raises(FileNotFoundError):
        load_calibration_config(tmp_path / "does_not_exist.yaml")


# [TEST] Reject steering trims that break min < center < max ordering.
def test_invalid_steering_pwm_order_raises(tmp_path: Path) -> None:
    raw = yaml.safe_load(DEFAULT_CALIBRATION_CONFIG_PATH.read_text(encoding="utf-8"))
    raw["steering"]["pwm_center_us"] = 2100
    bad_path = tmp_path / "bad_cal.yaml"
    bad_path.write_text(yaml.safe_dump(raw), encoding="utf-8")

    with pytest.raises(ValueError, match="steering PWM"):
        load_calibration_config(bad_path)


# [TEST] Reject throttle trims that break brake < neutral < min_forward <= max_forward.
def test_invalid_throttle_pwm_order_raises(tmp_path: Path) -> None:
    raw = yaml.safe_load(DEFAULT_CALIBRATION_CONFIG_PATH.read_text(encoding="utf-8"))
    raw["throttle"]["pwm_min_forward_us"] = 1450
    bad_path = tmp_path / "bad_cal.yaml"
    bad_path.write_text(yaml.safe_dump(raw), encoding="utf-8")

    with pytest.raises(ValueError, match="throttle PWM"):
        load_calibration_config(bad_path)


# [TEST] Reject top + bottom crop fractions that leave zero image height.
def test_invalid_crop_fraction_sum_raises(tmp_path: Path) -> None:
    raw = yaml.safe_load(DEFAULT_ROBOT_CONFIG_PATH.read_text(encoding="utf-8"))
    raw["preprocess"]["crop_top_fraction"] = 0.6
    raw["preprocess"]["crop_bottom_fraction"] = 0.4
    bad_path = tmp_path / "bad_robot.yaml"
    bad_path.write_text(yaml.safe_dump(raw), encoding="utf-8")

    with pytest.raises(ValueError, match="sum to < 1.0"):
        load_robot_config(bad_path)


# [TEST] Reject unsupported color formats outside RGB / BGR.
def test_invalid_color_format_raises(tmp_path: Path) -> None:
    raw = yaml.safe_load(DEFAULT_ROBOT_CONFIG_PATH.read_text(encoding="utf-8"))
    raw["preprocess"]["color_format"] = "HSV"
    bad_path = tmp_path / "bad_robot.yaml"
    bad_path.write_text(yaml.safe_dump(raw), encoding="utf-8")

    with pytest.raises(ValueError, match="color_format"):
        load_robot_config(bad_path)


# [TEST] Reject non-positive control loop target FPS.
def test_invalid_loop_fps_raises(tmp_path: Path) -> None:
    raw = yaml.safe_load(DEFAULT_ROBOT_CONFIG_PATH.read_text(encoding="utf-8"))
    raw["control"]["loop_fps"] = 0
    bad_path = tmp_path / "bad_robot.yaml"
    bad_path.write_text(yaml.safe_dump(raw), encoding="utf-8")

    with pytest.raises(ValueError, match="loop_fps"):
        load_robot_config(bad_path)


# [TEST] Reject steering and throttle mapped to the same RP1 PWM channel.
def test_duplicate_pwm_channels_raise(tmp_path: Path) -> None:
    raw = yaml.safe_load(DEFAULT_CALIBRATION_CONFIG_PATH.read_text(encoding="utf-8"))
    raw["pins"]["throttle_pwm_channel"] = raw["pins"]["steering_pwm_channel"]
    bad_path = tmp_path / "bad_cal.yaml"
    bad_path.write_text(yaml.safe_dump(raw), encoding="utf-8")

    with pytest.raises(ValueError, match="must be different"):
        load_calibration_config(bad_path)


# [TEST] Reject CH6 record switch mapped onto the same GPIO pin as the RPM sensor.
def test_duplicate_rpm_and_record_switch_gpio_raises(tmp_path: Path) -> None:
    raw = yaml.safe_load(DEFAULT_CALIBRATION_CONFIG_PATH.read_text(encoding="utf-8"))
    raw["pins"]["record_switch_gpio_pin"] = raw["pins"]["rpm_gpio_pin"]
    bad_path = tmp_path / "bad_cal.yaml"
    bad_path.write_text(yaml.safe_dump(raw), encoding="utf-8")

    with pytest.raises(ValueError, match="must be different"):
        load_calibration_config(bad_path)


# [TEST] Reject invalid record_switch PWM threshold ordering (off > on).
def test_invalid_record_switch_thresholds_raise(tmp_path: Path) -> None:
    raw = yaml.safe_load(DEFAULT_CALIBRATION_CONFIG_PATH.read_text(encoding="utf-8"))
    raw["record_switch"]["pwm_off_threshold_us"] = 1400
    raw["record_switch"]["pwm_on_threshold_us"] = 1300
    bad_path = tmp_path / "bad_cal.yaml"
    bad_path.write_text(yaml.safe_dump(raw), encoding="utf-8")

    with pytest.raises(ValueError, match="record_switch PWM"):
        load_calibration_config(bad_path)


# [TEST] Reject unsupported camera power_line_frequency values.
def test_invalid_power_line_frequency_raises(tmp_path: Path) -> None:
    raw = yaml.safe_load(DEFAULT_ROBOT_CONFIG_PATH.read_text(encoding="utf-8"))
    raw["camera"]["power_line_frequency"] = "120hz"
    bad_path = tmp_path / "bad_robot.yaml"
    bad_path.write_text(yaml.safe_dump(raw), encoding="utf-8")

    with pytest.raises(ValueError, match="power_line_frequency"):
        load_robot_config(bad_path)
