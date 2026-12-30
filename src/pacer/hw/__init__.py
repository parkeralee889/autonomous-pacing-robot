# [FOR PI + PC TESTING] Hardware package exports:
#   - [FOR PI]:              SysfsPWMOutput, detect_pwm_chip, ActuatorController,
#                            LgpioRPMSensor, SpeedReading, PulseSpeedEstimator,
#                            steering_to_pwm_us, throttle_to_pwm_us,
#                            pulses_per_second_to_speed
#   - [FOR PC TESTING]:      MockPWMOutput, MockRPMSensor
#   - [FOR PI + PC TESTING]: PWMOutput, RPMSensor, create_pwm_output, create_rpm_sensor
#
# Design note:
#   Re-exports both real Raspberry Pi 5 hardware drivers (`SysfsPWMOutput`, `LgpioRPMSensor`)
#   and their in-memory PC mocks (`MockPWMOutput`, `MockRPMSensor`) alongside auto-detecting
#   factory functions (`create_pwm_output`, `create_rpm_sensor`). Callers can import everything
#   from `pacer.hw` without coupling to a specific backend.
"""Hardware drivers for Raspberry Pi 5 (with PC mocks)."""

from pacer.hw.pwm import (
    ActuatorController,
    MockPWMOutput,
    PWMOutput,
    SysfsPWMOutput,
    clamp,
    create_pwm_output,
    detect_pwm_chip,
    steering_to_pwm_us,
    throttle_to_pwm_us,
)
from pacer.hw.rpm import (
    MPS_TO_MPH,
    LgpioRPMSensor,
    MockRPMSensor,
    PulseSpeedEstimator,
    RPMSensor,
    SpeedReading,
    create_rpm_sensor,
    pulses_per_second_to_speed,
)

# Explicit public API for `pacer.hw`.
__all__ = [
    "MPS_TO_MPH",
    "ActuatorController",
    "LgpioRPMSensor",
    "MockPWMOutput",
    "MockRPMSensor",
    "PWMOutput",
    "PulseSpeedEstimator",
    "RPMSensor",
    "SpeedReading",
    "SysfsPWMOutput",
    "clamp",
    "create_pwm_output",
    "create_rpm_sensor",
    "detect_pwm_chip",
    "pulses_per_second_to_speed",
    "steering_to_pwm_us",
    "throttle_to_pwm_us",
]
