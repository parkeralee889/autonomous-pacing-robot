# [FOR PI] Background daemon watching TX16S CH6 (Pi 5 GPIO 27) to start/stop SessionRecorder.
# Passing --synthetic --mock allows dry-run testing on Windows without Pi hardware.
#
# Design overview:
#   - Listens to FlySky FS-iA10B CH6 via `LgpioRCSwitch` (Pi 5 GPIO 27 / Pin 13).
#   - Startup safety latch: if switch SC is already in the recording position when the daemon
#     boots, it waits until SC returns to OFF (~988 us) once before arming.
#   - Each OFF -> ON transition (SC hitting ~1500 us, and staying ON if overshot to ~2012 us)
#     opens the camera and writes a self-contained session under `data/sessions/<timestamp>_rc/`.
#   - Returning SC to OFF (~988 us) or losing RC signal cleanly stops SessionRecorder, finalizes
#     `video.avi` + `frames.csv` + `session.json`, and returns to idle waiting for the next lap.
#   - Optional live RPM telemetry (`rpm`, `speed_mps`) is written into `frames.csv` per frame.
"""Background daemon controlling track session recording from TX16S CH6."""

from __future__ import annotations

import argparse
import logging
import signal
import time
from collections.abc import Callable, Sequence
from pathlib import Path

from pacer.camera import FrameSource, LatestFrameCamera, SyntheticTrackCamera, USBCamera
from pacer.config import (
    DEFAULT_CALIBRATION_CONFIG_PATH,
    DEFAULT_ROBOT_CONFIG_PATH,
    AppConfig,
    load_config,
)
from pacer.hw import RCSwitch, RPMSensor, create_rc_switch, create_rpm_sensor
from pacer.recorder import SessionRecorder, make_rpm_telemetry_fn

LOGGER = logging.getLogger("pacer.record_daemon")


# [CLASS] Best-effort Raspberry Pi onboard ACT LED feedback (silently no-ops if unavailable).
class ActivityLED:
    """Optional sysfs LED indicator on Raspberry Pi 5 (never fails if permissions are missing)."""

    def __init__(self, led_dir: Path = Path("/sys/class/leds/ACT"), *, enabled: bool = True) -> None:
        self._led_dir = led_dir
        self._enabled = enabled and led_dir.exists()
        self._original_trigger: str | None = None

    def _read_active_trigger(self) -> str | None:
        trigger_file = self._led_dir / "trigger"
        try:
            text = trigger_file.read_text(encoding="utf-8")
        except OSError:
            return None
        for token in text.split():
            if token.startswith("[") and token.endswith("]"):
                return token[1:-1]
        return None

    def set_recording(self, recording: bool) -> None:
        if not self._enabled:
            return
        trigger_file = self._led_dir / "trigger"
        brightness_file = self._led_dir / "brightness"
        try:
            if recording:
                if self._original_trigger is None:
                    self._original_trigger = self._read_active_trigger()
                trigger_file.write_text("none\n", encoding="utf-8")
                brightness_file.write_text("1\n", encoding="utf-8")
            else:
                if self._original_trigger is not None:
                    trigger_file.write_text(f"{self._original_trigger}\n", encoding="utf-8")
                    self._original_trigger = None
                else:
                    brightness_file.write_text("0\n", encoding="utf-8")
        except OSError:
            # Non-root users without udev LED permissions simply skip LED feedback.
            self._enabled = False

    def restore(self) -> None:
        self.set_recording(False)


# [CLASS] State machine coordinating TX16S CH6 switch transitions with SessionRecorder lifecycles.
class RecordSwitchDaemon:
    """Watches an RCSwitch and starts/stops SessionRecorder on every OFF -> ON -> OFF cycle."""

    def __init__(
        self,
        app_cfg: AppConfig,
        rc_switch: RCSwitch,
        source_factory: Callable[[], FrameSource],
        *,
        rpm_sensor: RPMSensor | None = None,
        output_dir: str | Path | None = None,
        label: str | None = "rc",
        poll_interval_s: float = 0.05,
        require_off_before_arm: bool = True,
        led: ActivityLED | None = None,
    ) -> None:
        if poll_interval_s <= 0:
            raise ValueError(f"poll_interval_s must be > 0, got {poll_interval_s}.")
        self._app_cfg = app_cfg
        self._rc_switch = rc_switch
        self._source_factory = source_factory
        self._rpm_sensor = rpm_sensor
        self._output_dir = output_dir
        self._label = label
        self._poll_interval_s = float(poll_interval_s)
        self._require_off_before_arm = bool(require_off_before_arm)
        self._led = led if led is not None else ActivityLED(enabled=False)
        self._shutdown_requested = False
        self.completed_sessions: list[Path] = []

    def request_shutdown(self) -> None:
        """Ask the daemon (and any active recording) to stop cleanly."""
        self._shutdown_requested = True

    def _build_telemetry_fn(self) -> Callable[[], dict[str, float | int | str]] | None:
        if self._rpm_sensor is None:
            return None
        return make_rpm_telemetry_fn(self._rpm_sensor)

    # [METHOD] Main event loop: arm on OFF, record while active, finalize on OFF or shutdown.
    def run(self, *, max_sessions: int | None = None) -> list[Path]:
        """Run until shutdown is requested (or max_sessions recordings complete)."""
        self._shutdown_requested = False
        armed = not self._require_off_before_arm
        waiting_for_off_after_error = False
        logged_unarmed = False

        telemetry_fn: Callable[[], dict[str, float | int | str]] | None = None
        rpm_opened = False

        if self._rpm_sensor is not None:
            try:
                self._rpm_sensor.open()
                rpm_opened = True
                telemetry_fn = self._build_telemetry_fn()
            except Exception as exc:  # noqa: BLE001
                LOGGER.warning("RPM sensor unavailable (%s); continuing without RPM telemetry.", exc)

        try:
            with self._rc_switch:
                LOGGER.info(
                    "Record daemon ready on GPIO %d (OFF <= %d us, ON >= %d us).",
                    self._app_cfg.calibration.pins.record_switch_gpio_pin,
                    self._app_cfg.calibration.record_switch.pwm_off_threshold_us,
                    self._app_cfg.calibration.record_switch.pwm_on_threshold_us,
                )

                while not self._shutdown_requested:
                    if max_sessions is not None and len(self.completed_sessions) >= max_sessions:
                        break

                    reading = self._rc_switch.read()

                    if not armed:
                        if not reading.active:
                            armed = True
                            LOGGER.info("Switch is OFF; recorder armed and waiting for CH6 trigger.")
                        elif not logged_unarmed:
                            LOGGER.warning(
                                "Switch was already ON at startup (%.1f us); flip SC to OFF once to arm.",
                                reading.pulse_us or 0.0,
                            )
                            logged_unarmed = True
                        time.sleep(self._poll_interval_s)
                        continue

                    if waiting_for_off_after_error:
                        if not reading.active:
                            waiting_for_off_after_error = False
                            LOGGER.info("Switch returned to OFF; ready to retry on next trigger.")
                        time.sleep(self._poll_interval_s)
                        continue

                    if not reading.active:
                        time.sleep(self._poll_interval_s)
                        continue

                    LOGGER.info(
                        "CH6 switch ON (%.1f us) — starting recording session.",
                        reading.pulse_us or 0.0,
                    )
                    self._led.set_recording(True)
                    try:
                        source = self._source_factory()
                        recorder = SessionRecorder(
                            source,
                            self._app_cfg,
                            output_dir=self._output_dir,
                            label=self._label,
                        )
                        session_dir = recorder.run(
                            preview=False,
                            telemetry_fn=telemetry_fn,
                            stop_requested=lambda: self._shutdown_requested
                            or not self._rc_switch.read().active,
                        )
                        self.completed_sessions.append(session_dir)
                        LOGGER.info("Recording finalized and saved to: %s", session_dir)
                    except Exception:
                        LOGGER.exception(
                            "Recording session failed; flip SC OFF and back ON to retry."
                        )
                        waiting_for_off_after_error = True
                    finally:
                        self._led.set_recording(False)
        except KeyboardInterrupt:
            pass
        finally:
            self._led.restore()
            if rpm_opened and self._rpm_sensor is not None:
                self._rpm_sensor.close()

        return list(self.completed_sessions)


# [FUNCTION] Build CLI argument parser for `pacer-record-daemon`.
def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pacer-record-daemon",
        description="Watch TX16S CH6 on Pi 5 GPIO and start/stop track recording sessions.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_ROBOT_CONFIG_PATH,
        help="Path to robot YAML config (default: config/robot.yaml).",
    )
    parser.add_argument(
        "--calibration",
        type=Path,
        default=DEFAULT_CALIBRATION_CONFIG_PATH,
        help="Path to calibration YAML config (default: config/calibration.yaml).",
    )
    parser.add_argument(
        "--label",
        type=str,
        default="rc",
        help="Short tag appended to each recorded session folder (default: rc).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Override recorder.output_dir from robot.yaml.",
    )
    parser.add_argument(
        "--poll-interval",
        type=float,
        default=0.05,
        help="Switch poll interval in seconds while idle (default: 0.05).",
    )
    parser.add_argument(
        "--no-rpm",
        action="store_true",
        help="Disable logging motor RPM and ground speed into frames.csv.",
    )
    parser.add_argument(
        "--no-led",
        action="store_true",
        help="Disable Pi 5 onboard ACT LED recording indicator.",
    )
    parser.add_argument(
        "--allow-start-on",
        action="store_true",
        help="Allow recording immediately if CH6 is already ON at daemon startup.",
    )
    parser.add_argument(
        "--synthetic",
        action="store_true",
        help="Use SyntheticTrackCamera instead of a real USB camera.",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Use MockRCSwitch / MockRPMSensor instead of Pi 5 GPIO.",
    )
    return parser


# [FUNCTION] Build a fresh FrameSource for each new recording session.
def _make_source_factory(app_cfg: AppConfig, *, synthetic: bool) -> Callable[[], FrameSource]:
    def _factory() -> FrameSource:
        if synthetic:
            return SyntheticTrackCamera(
                width=app_cfg.robot.camera.capture_width,
                height=app_cfg.robot.camera.capture_height,
                fps=float(app_cfg.robot.recorder.record_fps),
            )
        usb_cam = USBCamera(app_cfg.robot.camera)
        return (
            LatestFrameCamera(usb_cam)
            if app_cfg.robot.camera.use_latest_frame_thread
            else usb_cam
        )

    return _factory


# [FUNCTION] CLI entry point for running the CH6-controlled recording daemon.
def main(argv: Sequence[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    args = build_arg_parser().parse_args(argv)

    app_cfg = load_config(args.config, args.calibration)
    rc_switch = create_rc_switch(app_cfg.calibration, mock=args.mock)
    rpm_sensor = (
        None if args.no_rpm else create_rpm_sensor(app_cfg.calibration, mock=args.mock)
    )
    source_factory = _make_source_factory(app_cfg, synthetic=args.synthetic)

    daemon = RecordSwitchDaemon(
        app_cfg,
        rc_switch,
        source_factory,
        rpm_sensor=rpm_sensor,
        output_dir=args.output_dir,
        label=args.label,
        poll_interval_s=args.poll_interval,
        require_off_before_arm=not args.allow_start_on,
        led=ActivityLED(enabled=not args.no_led),
    )

    def _handle_signal(signum: int, _frame: object) -> None:
        LOGGER.info("Received signal %d — shutting down cleanly.", signum)
        daemon.request_shutdown()

    signal.signal(signal.SIGINT, _handle_signal)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_signal)

    daemon.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
