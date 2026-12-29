# [FOR PI + PC TESTING] Hardware package exports:
#   - [FOR PI]:              SysfsPWMOutput, detect_pwm_chip, ActuatorController,
#                            LgpioRPMSensor, SpeedReading, PulseSpeedEstimator,
#                            steering_to_pwm_us, throttle_to_pwm_us,
#                            pulses_per_second_to_speed
#   - [FOR PC TESTING]:      MockPWMOutput, MockRPMSensor
#   - [FOR PI + PC TESTING]: PWMOutput, RPMSensor, create_pwm_output, create_rpm_sensor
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
