# [FOR PI] Launcher for the TX16S CH6 switch-controlled recording daemon on Pi 5.
#
# Design note:
#   Thin wrapper script so systemd or manual SSH can launch `scripts/record_daemon.py`
#   directly from the repo root (or invoke the installed `pacer-record-daemon` entry point).
"""Thin wrapper script to launch the CH6 switch-controlled recording daemon."""

from pacer.record_daemon import main

if __name__ == "__main__":
    raise SystemExit(main())
