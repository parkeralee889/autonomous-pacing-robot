# [FOR PI] Launcher to record track laps on the Pi 5 (use --synthetic [FOR PC TESTING] on Windows).
"""Thin wrapper script to launch the track session recorder."""

from pacer.recorder import main

if __name__ == "__main__":
    raise SystemExit(main())
