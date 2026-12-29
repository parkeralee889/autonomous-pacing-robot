# [FOR PI + PC TESTING] Package root — exposes config loaders used on both Pi 5 and PC.
"""Core software package for the autonomous track pacing robot."""

from pacer.config import (
    AppConfig,
    CalibrationConfig,
    RobotConfig,
    load_calibration_config,
    load_config,
    load_robot_config,
)

__version__ = "0.1.0"

__all__ = [
    "AppConfig",
    "CalibrationConfig",
    "RobotConfig",
    "__version__",
    "load_calibration_config",
    "load_config",
    "load_robot_config",
]
