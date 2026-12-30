# [FOR PI + PC TESTING] Package root — exposes config loaders used on both Pi 5 and PC.
#
# Design note:
#   This file acts as a thin "facade" for the `pacer` package. Instead of forcing callers
#   to remember deep submodule paths (like `from pacer.config import load_config`), it
#   re-exports the top-level config classes, loader functions, and `__version__` here.
#   Listing them in `__all__` explicitly defines the package's public API.
"""Core software package for the autonomous track pacing robot."""

from pacer.config import (
    AppConfig,
    CalibrationConfig,
    RobotConfig,
    load_calibration_config,
    load_config,
    load_robot_config,
)

# Public package version string (kept in sync with pyproject.toml).
__version__ = "0.1.0"

# Explicit public exports for `from pacer import ...` and documentation tools.
__all__ = [
    "AppConfig",
    "CalibrationConfig",
    "RobotConfig",
    "__version__",
    "load_calibration_config",
    "load_config",
    "load_robot_config",
]
