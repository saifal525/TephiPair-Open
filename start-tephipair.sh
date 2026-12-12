#!/bin/sh
set -eu
cd "$(dirname "$0")"
command -v python3.12 >/dev/null || { echo 'Install Python 3.12 with Tk from https://www.python.org/downloads/'; exit 1; }
if ! python3.12 -c 'import tkinter, venv, ensurepip' 2>/dev/null; then
    echo 'Python 3.12 needs Tk and venv. On Ubuntu 24.04 install python3-tk and python3-venv.'
    exit 1
fi
if [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
    echo 'Open a terminal in a graphical desktop session to use TephiPair.'
    exit 1
fi
exec python3.12 bootstrap.py "$@"
