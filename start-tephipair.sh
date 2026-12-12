#!/bin/sh
set -eu
cd "$(dirname "$0")"
command -v python3.12 >/dev/null || { echo 'Install Python 3.12 with Tk from https://www.python.org/downloads/'; exit 1; }
exec python3.12 bootstrap.py "$@"
