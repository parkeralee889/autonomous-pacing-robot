# [FOR PI] Launcher to record track laps on the Pi 5 (use --synthetic [FOR PC TESTING] on Windows).
#
# Design note:
#   Thin wrapper script so you can run `scripts/record_session.py` directly from the repo
#   even without invoking the installed `pacer-record` console entry point from pyproject.toml.
"""Thin wrapper script to launch the track session recorder."""

from pacer.recorder import main

if __name__ == "__main__":
    raise SystemExit(main())
