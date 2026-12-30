# [FOR PC TESTING] Launcher for the Windows PC video replay and overlay tool.
#
# Design note:
#   Thin wrapper script so you can run `scripts/replay_session.py` directly from the repo
#   even without invoking the installed `pacer-replay` console entry point from pyproject.toml.
"""Thin wrapper script to launch the PC video replay and overlay tool."""

from pacer.replay import main

if __name__ == "__main__":
    raise SystemExit(main())
