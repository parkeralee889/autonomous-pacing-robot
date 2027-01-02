# [FOR PI + PC TESTING] Loads and validates robot.yaml + calibration.yaml on both Pi 5 and PC.
#
# Design overview:
#   - Two separate YAML files keep concerns clean:
#       * `config/robot.yaml`       -> software/algorithm tuning (crop, FPS, PID gains)
#       * `config/calibration.yaml` -> physical car measurements, servo/ESC trims, and Pi pins
#     Tuning the algorithm never risks overwriting your bench-calibrated hardware trims.
#   - Every config section is parsed into a `frozen=True` dataclass so runtime code cannot
#     accidentally mutate trims or settings mid-run.
#   - Validation runs eagerly in `__post_init__` ("fail fast") so bad values are rejected at
#     startup before any PWM signal is sent to the servo or ESC.
"""Typed YAML configuration loading and validation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import yaml

DEFAULT_ROBOT_CONFIG_PATH = Path("config/robot.yaml")
DEFAULT_CALIBRATION_CONFIG_PATH = Path("config/calibration.yaml")


# [HELPER] Verify a parsed YAML value is a dictionary/mapping before indexing keys.
def _require_mapping(data: Any, context: str) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError(f"Expected a mapping for '{context}', got {type(data).__name__}.")
    return data


# [HELPER] Check that every required key exists in a YAML section and report all missing ones.
def _require_keys(data: dict[str, Any], keys: tuple[str, ...], context: str) -> None:
    missing = [key for key in keys if key not in data]
    if missing:
        raise ValueError(f"Missing required keys in '{context}': {', '.join(missing)}.")


# [HELPER] Read a YAML file safely (`safe_load`) and ensure its top level is a mapping.
def _load_yaml_mapping(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    return _require_mapping(raw, str(path))


# [CLASS] Physical drivetrain and wheel measurements used to convert motor RPM pulses to speed.
@dataclass(frozen=True)
class VehicleCalibration:
    model: str
    wheelbase_m: float
    tire_diameter_m: float
    gear_ratio: float
    rpm_pulses_per_motor_rev: int
    speed_scale_factor: float

    def __post_init__(self) -> None:
        if self.wheelbase_m <= 0:
            raise ValueError(f"vehicle.wheelbase_m must be > 0, got {self.wheelbase_m}.")
        if self.tire_diameter_m <= 0:
            raise ValueError(f"vehicle.tire_diameter_m must be > 0, got {self.tire_diameter_m}.")
        if self.gear_ratio <= 0:
            raise ValueError(f"vehicle.gear_ratio must be > 0, got {self.gear_ratio}.")
        if self.rpm_pulses_per_motor_rev < 1:
            raise ValueError(
                "vehicle.rpm_pulses_per_motor_rev must be >= 1, "
                f"got {self.rpm_pulses_per_motor_rev}."
            )
        if self.speed_scale_factor <= 0:
            raise ValueError(
                f"vehicle.speed_scale_factor must be > 0, got {self.speed_scale_factor}."
            )


# [CLASS] Camera mounting geometry and optical FOV specs from the assembled car.
@dataclass(frozen=True)
class CameraCalibration:
    model: str
    mount_height_m: float
    pitch_down_deg: float
    hfov_deg: float
    vfov_deg: float

    def __post_init__(self) -> None:
        if self.mount_height_m <= 0:
            raise ValueError(f"camera.mount_height_m must be > 0, got {self.mount_height_m}.")
        if not (0.0 < self.hfov_deg < 180.0):
            raise ValueError(f"camera.hfov_deg must be in (0, 180), got {self.hfov_deg}.")
        if not (0.0 < self.vfov_deg < 180.0):
            raise ValueError(f"camera.vfov_deg must be in (0, 180), got {self.vfov_deg}.")


# [CLASS] Steering servo RC pulse limits (microseconds), center trim, and inversion flag.
@dataclass(frozen=True)
class SteeringCalibration:
    pwm_min_us: int
    pwm_center_us: int
    pwm_max_us: int
    invert: bool
    max_steer_deg: float

    def __post_init__(self) -> None:
        # Strict ordering guarantees left < straight < right so scaling math never flips or divides by zero.
        if not (self.pwm_min_us < self.pwm_center_us < self.pwm_max_us):
            raise ValueError(
                "steering PWM values must satisfy pwm_min_us < pwm_center_us < pwm_max_us, "
                f"got min={self.pwm_min_us}, center={self.pwm_center_us}, max={self.pwm_max_us}."
            )
        if self.max_steer_deg <= 0:
            raise ValueError(f"steering.max_steer_deg must be > 0, got {self.max_steer_deg}.")


# [CLASS] ESC throttle RC pulse bounds (brake, neutral, deadband floor, and max forward cap).
@dataclass(frozen=True)
class ThrottleCalibration:
    pwm_neutral_us: int
    pwm_min_forward_us: int
    pwm_max_forward_us: int
    pwm_brake_us: int
    invert: bool

    def __post_init__(self) -> None:
        # Strict ordering prevents overlapping brake/neutral/forward zones or accidental reverse scaling.
        if not (
            self.pwm_brake_us
            < self.pwm_neutral_us
            < self.pwm_min_forward_us
            <= self.pwm_max_forward_us
        ):
            raise ValueError(
                "throttle PWM values must satisfy "
                "pwm_brake_us < pwm_neutral_us < pwm_min_forward_us <= pwm_max_forward_us, "
                f"got brake={self.pwm_brake_us}, neutral={self.pwm_neutral_us}, "
                f"min_forward={self.pwm_min_forward_us}, max_forward={self.pwm_max_forward_us}."
            )


# [CLASS] RC transmitter CH6 record-switch PWM thresholds, hysteresis, and timeout.
@dataclass(frozen=True)
class RecordSwitchCalibration:
    pwm_min_valid_us: int
    pwm_off_threshold_us: int
    pwm_on_threshold_us: int
    pwm_max_valid_us: int
    confirm_pulses: int
    signal_timeout_s: float

    def __post_init__(self) -> None:
        if not (
            0
            < self.pwm_min_valid_us
            < self.pwm_off_threshold_us
            <= self.pwm_on_threshold_us
            < self.pwm_max_valid_us
        ):
            raise ValueError(
                "record_switch PWM thresholds must satisfy "
                "0 < pwm_min_valid_us < pwm_off_threshold_us <= pwm_on_threshold_us < pwm_max_valid_us, "
                f"got min={self.pwm_min_valid_us}, off={self.pwm_off_threshold_us}, "
                f"on={self.pwm_on_threshold_us}, max={self.pwm_max_valid_us}."
            )
        if self.confirm_pulses < 1:
            raise ValueError(
                f"record_switch.confirm_pulses must be >= 1, got {self.confirm_pulses}."
            )
        if self.signal_timeout_s <= 0:
            raise ValueError(
                f"record_switch.signal_timeout_s must be > 0, got {self.signal_timeout_s}."
            )


# [CLASS] Raspberry Pi 5 hardware pin, PWM chip/channel, and GPIO input settings.
@dataclass(frozen=True)
class PinsCalibration:
    pwm_chip: int | str
    pwm_frequency_hz: int
    steering_pwm_channel: int
    throttle_pwm_channel: int
    rpm_gpio_pin: int
    rpm_debounce_us: int
    rpm_zero_timeout_s: float
    record_switch_gpio_pin: int = 27

    def __post_init__(self) -> None:
        # Check bool before int because in Python `bool` is a subclass of `int` (`isinstance(True, int)` is True).
        if isinstance(self.pwm_chip, bool):
            raise ValueError(
                f"pins.pwm_chip must be 'auto' or a non-negative integer, got {self.pwm_chip!r}."
            )
        if isinstance(self.pwm_chip, int):
            if self.pwm_chip < 0:
                raise ValueError(f"pins.pwm_chip must be >= 0, got {self.pwm_chip}.")
        elif self.pwm_chip != "auto":
            raise ValueError(
                f"pins.pwm_chip must be 'auto' or a non-negative integer, got {self.pwm_chip!r}."
            )
        if self.pwm_frequency_hz <= 0:
            raise ValueError(
                f"pins.pwm_frequency_hz must be > 0, got {self.pwm_frequency_hz}."
            )
        if self.steering_pwm_channel < 0:
            raise ValueError(
                f"pins.steering_pwm_channel must be >= 0, got {self.steering_pwm_channel}."
            )
        if self.throttle_pwm_channel < 0:
            raise ValueError(
                f"pins.throttle_pwm_channel must be >= 0, got {self.throttle_pwm_channel}."
            )
        # Prevent steering and throttle from accidentally fighting over the same RP1 PWM channel.
        if self.steering_pwm_channel == self.throttle_pwm_channel:
            raise ValueError(
                "pins.steering_pwm_channel and pins.throttle_pwm_channel must be different, "
                f"both got {self.steering_pwm_channel}."
            )
        if self.rpm_gpio_pin < 0:
            raise ValueError(f"pins.rpm_gpio_pin must be >= 0, got {self.rpm_gpio_pin}.")
        if self.rpm_debounce_us < 0:
            raise ValueError(f"pins.rpm_debounce_us must be >= 0, got {self.rpm_debounce_us}.")
        if self.rpm_zero_timeout_s <= 0:
            raise ValueError(
                f"pins.rpm_zero_timeout_s must be > 0, got {self.rpm_zero_timeout_s}."
            )
        if self.record_switch_gpio_pin < 0:
            raise ValueError(
                f"pins.record_switch_gpio_pin must be >= 0, got {self.record_switch_gpio_pin}."
            )
        if self.record_switch_gpio_pin == self.rpm_gpio_pin:
            raise ValueError(
                "pins.record_switch_gpio_pin and pins.rpm_gpio_pin must be different, "
                f"both got {self.record_switch_gpio_pin}."
            )


# [CLASS] Top-level container grouping all physical settings from config/calibration.yaml.
@dataclass(frozen=True)
class CalibrationConfig:
    vehicle: VehicleCalibration
    camera: CameraCalibration
    steering: SteeringCalibration
    throttle: ThrottleCalibration
    pins: PinsCalibration
    record_switch: RecordSwitchCalibration = RecordSwitchCalibration(
        pwm_min_valid_us=800,
        pwm_off_threshold_us=1200,
        pwm_on_threshold_us=1300,
        pwm_max_valid_us=2200,
        confirm_pulses=3,
        signal_timeout_s=0.5,
    )

    # Converts nested dataclasses to plain dicts for embedding a snapshot inside session.json.
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# [CLASS] USB camera capture settings (resolution, MJPG codec, target FPS, buffering).
@dataclass(frozen=True)
class CameraConfig:
    device: int | str
    fourcc: str
    capture_width: int
    capture_height: int
    target_fps: int
    buffer_size: int
    use_latest_frame_thread: bool = True
    power_line_frequency: str = "disabled"

    def __post_init__(self) -> None:
        if len(self.fourcc) != 4:
            raise ValueError(f"camera.fourcc must be exactly 4 characters, got {self.fourcc!r}.")
        if self.capture_width <= 0:
            raise ValueError(f"camera.capture_width must be > 0, got {self.capture_width}.")
        if self.capture_height <= 0:
            raise ValueError(f"camera.capture_height must be > 0, got {self.capture_height}.")
        if self.target_fps <= 0:
            raise ValueError(f"camera.target_fps must be > 0, got {self.target_fps}.")
        if self.buffer_size < 1:
            raise ValueError(f"camera.buffer_size must be >= 1, got {self.buffer_size}.")
        if self.power_line_frequency not in ("disabled", "50hz", "60hz"):
            raise ValueError(
                "camera.power_line_frequency must be 'disabled', '50hz', or '60hz', "
                f"got {self.power_line_frequency!r}."
            )


# [CLASS] Image crop, resize, and color-order contract shared by Pi, PC replay, and ML training.
@dataclass(frozen=True)
class PreprocessConfig:
    crop_top_fraction: float
    crop_bottom_fraction: float
    output_width: int
    output_height: int
    color_format: str

    def __post_init__(self) -> None:
        if not (0.0 <= self.crop_top_fraction < 1.0):
            raise ValueError(
                f"preprocess.crop_top_fraction must be in [0, 1), got {self.crop_top_fraction}."
            )
        if not (0.0 <= self.crop_bottom_fraction < 1.0):
            raise ValueError(
                "preprocess.crop_bottom_fraction must be in [0, 1), "
                f"got {self.crop_bottom_fraction}."
            )
        if self.crop_top_fraction + self.crop_bottom_fraction >= 1.0:
            raise ValueError(
                "preprocess crop fractions must sum to < 1.0, got "
                f"top={self.crop_top_fraction}, bottom={self.crop_bottom_fraction}."
            )
        if self.output_width <= 0:
            raise ValueError(f"preprocess.output_width must be > 0, got {self.output_width}.")
        if self.output_height <= 0:
            raise ValueError(f"preprocess.output_height must be > 0, got {self.output_height}.")
        if self.color_format not in ("RGB", "BGR"):
            raise ValueError(
                f"preprocess.color_format must be 'RGB' or 'BGR', got {self.color_format!r}."
            )


# [CLASS] Settings for the lane-stripe perception CNN (row anchors and confidence cutoff).
@dataclass(frozen=True)
class PerceptionConfig:
    target_stripe: str
    num_row_anchors: int
    min_confidence: float

    def __post_init__(self) -> None:
        if not self.target_stripe:
            raise ValueError("perception.target_stripe must be non-empty.")
        if self.num_row_anchors < 2:
            raise ValueError(
                f"perception.num_row_anchors must be >= 2, got {self.num_row_anchors}."
            )
        if not (0.0 <= self.min_confidence <= 1.0):
            raise ValueError(
                f"perception.min_confidence must be in [0, 1], got {self.min_confidence}."
            )


# [CLASS] Session recording output folder, video format/codec, and disk write frame rate.
@dataclass(frozen=True)
class RecorderConfig:
    output_dir: str
    video_format: str
    video_codec: str
    record_fps: int

    def __post_init__(self) -> None:
        if not self.output_dir:
            raise ValueError("recorder.output_dir must be non-empty.")
        if self.video_format not in ("avi", "mp4"):
            raise ValueError(
                f"recorder.video_format must be 'avi' or 'mp4', got {self.video_format!r}."
            )
        if len(self.video_codec) != 4:
            raise ValueError(
                f"recorder.video_codec must be exactly 4 characters, got {self.video_codec!r}."
            )
        if self.record_fps <= 0:
            raise ValueError(f"recorder.record_fps must be > 0, got {self.record_fps}.")


# [CLASS] Control loop rate, Pure Pursuit lookahead bounds, and speed PID gains.
@dataclass(frozen=True)
class ControlConfig:
    loop_fps: int
    lookahead_min_m: float
    lookahead_max_m: float
    lookahead_speed_gain: float
    speed_kp: float
    speed_ki: float
    speed_kd: float

    def __post_init__(self) -> None:
        if self.loop_fps <= 0:
            raise ValueError(f"control.loop_fps must be > 0, got {self.loop_fps}.")
        if self.lookahead_min_m <= 0:
            raise ValueError(f"control.lookahead_min_m must be > 0, got {self.lookahead_min_m}.")
        if self.lookahead_max_m < self.lookahead_min_m:
            raise ValueError(
                "control.lookahead_max_m must be >= lookahead_min_m, "
                f"got min={self.lookahead_min_m}, max={self.lookahead_max_m}."
            )


# [CLASS] Top-level container grouping all software/tuning settings from config/robot.yaml.
@dataclass(frozen=True)
class RobotConfig:
    camera: CameraConfig
    preprocess: PreprocessConfig
    perception: PerceptionConfig
    recorder: RecorderConfig
    control: ControlConfig

    # Plain-dict snapshot saved inside session.json so every recording knows how it was tuned.
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# [CLASS] Combined runtime config bundling both RobotConfig and CalibrationConfig together.
@dataclass(frozen=True)
class AppConfig:
    robot: RobotConfig
    calibration: CalibrationConfig

    # Serializes both configs together for session.json provenance metadata.
    def to_dict(self) -> dict[str, Any]:
        return {
            "robot": self.robot.to_dict(),
            "calibration": self.calibration.to_dict(),
        }


# [FUNCTION] Parse, type-convert, and validate config/calibration.yaml into CalibrationConfig.
def load_calibration_config(path: str | Path = DEFAULT_CALIBRATION_CONFIG_PATH) -> CalibrationConfig:
    """Load and validate physical vehicle/hardware calibration from YAML."""
    data = _load_yaml_mapping(Path(path))
    _require_keys(
        data,
        ("vehicle", "camera", "steering", "throttle", "record_switch", "pins"),
        "calibration",
    )

    v = _require_mapping(data["vehicle"], "calibration.vehicle")
    _require_keys(
        v,
        (
            "model",
            "wheelbase_m",
            "tire_diameter_m",
            "gear_ratio",
            "rpm_pulses_per_motor_rev",
            "speed_scale_factor",
        ),
        "calibration.vehicle",
    )

    c = _require_mapping(data["camera"], "calibration.camera")
    _require_keys(
        c,
        ("model", "mount_height_m", "pitch_down_deg", "hfov_deg", "vfov_deg"),
        "calibration.camera",
    )

    s = _require_mapping(data["steering"], "calibration.steering")
    _require_keys(
        s,
        ("pwm_min_us", "pwm_center_us", "pwm_max_us", "invert", "max_steer_deg"),
        "calibration.steering",
    )

    t = _require_mapping(data["throttle"], "calibration.throttle")
    _require_keys(
        t,
        (
            "pwm_neutral_us",
            "pwm_min_forward_us",
            "pwm_max_forward_us",
            "pwm_brake_us",
            "invert",
        ),
        "calibration.throttle",
    )

    rs = _require_mapping(data["record_switch"], "calibration.record_switch")
    _require_keys(
        rs,
        (
            "pwm_min_valid_us",
            "pwm_off_threshold_us",
            "pwm_on_threshold_us",
            "pwm_max_valid_us",
            "confirm_pulses",
            "signal_timeout_s",
        ),
        "calibration.record_switch",
    )

    p = _require_mapping(data["pins"], "calibration.pins")
    _require_keys(
        p,
        (
            "pwm_chip",
            "pwm_frequency_hz",
            "steering_pwm_channel",
            "throttle_pwm_channel",
            "rpm_gpio_pin",
            "rpm_debounce_us",
            "rpm_zero_timeout_s",
            "record_switch_gpio_pin",
        ),
        "calibration.pins",
    )
    # Preserve booleans so PinsCalibration.__post_init__ rejects `true`/`false` instead of casting to 1/0.
    raw_chip = p["pwm_chip"]
    if isinstance(raw_chip, bool):
        pwm_chip: int | str = raw_chip
    elif isinstance(raw_chip, int):
        pwm_chip = raw_chip
    else:
        pwm_chip = str(raw_chip).lower()

    return CalibrationConfig(
        vehicle=VehicleCalibration(
            model=str(v["model"]),
            wheelbase_m=float(v["wheelbase_m"]),
            tire_diameter_m=float(v["tire_diameter_m"]),
            gear_ratio=float(v["gear_ratio"]),
            rpm_pulses_per_motor_rev=int(v["rpm_pulses_per_motor_rev"]),
            speed_scale_factor=float(v["speed_scale_factor"]),
        ),
        camera=CameraCalibration(
            model=str(c["model"]),
            mount_height_m=float(c["mount_height_m"]),
            pitch_down_deg=float(c["pitch_down_deg"]),
            hfov_deg=float(c["hfov_deg"]),
            vfov_deg=float(c["vfov_deg"]),
        ),
        steering=SteeringCalibration(
            pwm_min_us=int(s["pwm_min_us"]),
            pwm_center_us=int(s["pwm_center_us"]),
            pwm_max_us=int(s["pwm_max_us"]),
            invert=bool(s["invert"]),
            max_steer_deg=float(s["max_steer_deg"]),
        ),
        throttle=ThrottleCalibration(
            pwm_neutral_us=int(t["pwm_neutral_us"]),
            pwm_min_forward_us=int(t["pwm_min_forward_us"]),
            pwm_max_forward_us=int(t["pwm_max_forward_us"]),
            pwm_brake_us=int(t["pwm_brake_us"]),
            invert=bool(t["invert"]),
        ),
        record_switch=RecordSwitchCalibration(
            pwm_min_valid_us=int(rs["pwm_min_valid_us"]),
            pwm_off_threshold_us=int(rs["pwm_off_threshold_us"]),
            pwm_on_threshold_us=int(rs["pwm_on_threshold_us"]),
            pwm_max_valid_us=int(rs["pwm_max_valid_us"]),
            confirm_pulses=int(rs["confirm_pulses"]),
            signal_timeout_s=float(rs["signal_timeout_s"]),
        ),
        pins=PinsCalibration(
            pwm_chip=pwm_chip,
            pwm_frequency_hz=int(p["pwm_frequency_hz"]),
            steering_pwm_channel=int(p["steering_pwm_channel"]),
            throttle_pwm_channel=int(p["throttle_pwm_channel"]),
            rpm_gpio_pin=int(p["rpm_gpio_pin"]),
            rpm_debounce_us=int(p["rpm_debounce_us"]),
            rpm_zero_timeout_s=float(p["rpm_zero_timeout_s"]),
            record_switch_gpio_pin=int(p["record_switch_gpio_pin"]),
        ),
    )


# [FUNCTION] Parse, type-convert, and validate config/robot.yaml into RobotConfig.
def load_robot_config(path: str | Path = DEFAULT_ROBOT_CONFIG_PATH) -> RobotConfig:
    """Load and validate robot software settings from YAML."""
    data = _load_yaml_mapping(Path(path))
    _require_keys(
        data,
        ("camera", "preprocess", "perception", "recorder", "control"),
        "robot",
    )

    cam = _require_mapping(data["camera"], "robot.camera")
    _require_keys(
        cam,
        (
            "device",
            "fourcc",
            "capture_width",
            "capture_height",
            "target_fps",
            "buffer_size",
            "use_latest_frame_thread",
            "power_line_frequency",
        ),
        "robot.camera",
    )

    prep = _require_mapping(data["preprocess"], "robot.preprocess")
    _require_keys(
        prep,
        (
            "crop_top_fraction",
            "crop_bottom_fraction",
            "output_width",
            "output_height",
            "color_format",
        ),
        "robot.preprocess",
    )

    perc = _require_mapping(data["perception"], "robot.perception")
    _require_keys(perc, ("target_stripe", "num_row_anchors", "min_confidence"), "robot.perception")

    rec = _require_mapping(data["recorder"], "robot.recorder")
    _require_keys(rec, ("output_dir", "video_format", "video_codec", "record_fps"), "robot.recorder")

    ctrl = _require_mapping(data["control"], "robot.control")
    _require_keys(
        ctrl,
        (
            "loop_fps",
            "lookahead_min_m",
            "lookahead_max_m",
            "lookahead_speed_gain",
            "speed_kp",
            "speed_ki",
            "speed_kd",
        ),
        "robot.control",
    )

    # Keep integer camera indices (e.g. 0) as int for OpenCV, and Linux device paths as str.
    raw_device = cam["device"]
    device: int | str = raw_device if isinstance(raw_device, int) else str(raw_device)

    return RobotConfig(
        camera=CameraConfig(
            device=device,
            fourcc=str(cam["fourcc"]).upper(),
            capture_width=int(cam["capture_width"]),
            capture_height=int(cam["capture_height"]),
            target_fps=int(cam["target_fps"]),
            buffer_size=int(cam["buffer_size"]),
            use_latest_frame_thread=bool(cam["use_latest_frame_thread"]),
            power_line_frequency=str(cam["power_line_frequency"]).lower(),
        ),
        preprocess=PreprocessConfig(
            crop_top_fraction=float(prep["crop_top_fraction"]),
            crop_bottom_fraction=float(prep["crop_bottom_fraction"]),
            output_width=int(prep["output_width"]),
            output_height=int(prep["output_height"]),
            color_format=str(prep["color_format"]).upper(),
        ),
        perception=PerceptionConfig(
            target_stripe=str(perc["target_stripe"]),
            num_row_anchors=int(perc["num_row_anchors"]),
            min_confidence=float(perc["min_confidence"]),
        ),
        recorder=RecorderConfig(
            output_dir=str(rec["output_dir"]),
            video_format=str(rec["video_format"]).lower(),
            video_codec=str(rec["video_codec"]).upper(),
            record_fps=int(rec["record_fps"]),
        ),
        control=ControlConfig(
            loop_fps=int(ctrl["loop_fps"]),
            lookahead_min_m=float(ctrl["lookahead_min_m"]),
            lookahead_max_m=float(ctrl["lookahead_max_m"]),
            lookahead_speed_gain=float(ctrl["lookahead_speed_gain"]),
            speed_kp=float(ctrl["speed_kp"]),
            speed_ki=float(ctrl["speed_ki"]),
            speed_kd=float(ctrl["speed_kd"]),
        ),
    )


# [FUNCTION] Convenience loader returning both software settings and physical calibration.
def load_config(
    robot_path: str | Path = DEFAULT_ROBOT_CONFIG_PATH,
    calibration_path: str | Path = DEFAULT_CALIBRATION_CONFIG_PATH,
) -> AppConfig:
    """Load both robot software settings and physical calibration."""
    return AppConfig(
        robot=load_robot_config(robot_path),
        calibration=load_calibration_config(calibration_path),
    )
