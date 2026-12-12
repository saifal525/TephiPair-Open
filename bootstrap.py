# Copyright 2026 Saif Obaid Saif AlDarmaki
# SPDX-License-Identifier: Apache-2.0
"""Local, version-checked installation."""

print("Saif AlDarmaki productions", flush=True)
import sys, subprocess, os
from pathlib import Path

if sys.version_info[:2] != (3, 12):
    sys.exit("Install Python 3.12 with Tk from https://www.python.org/downloads/")
import tkinter

root = Path(__file__).resolve().parent
os.chdir(root)
env = root / ".venv"
exe = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def run(*args):
    subprocess.run(args, check=True)


if not exe.exists():
    print("Creating an isolated Python environment…", flush=True)
    run(sys.executable, "-m", "venv", env)
print("Checking scientific packages…", flush=True)
check = """import sys
from importlib.metadata import version, PackageNotFoundError
assert sys.version_info[:2]==(3,12) and sys.prefix!=sys.base_prefix
try:
    for line in open('requirements.txt'):
        name,pin=line.strip().split('==')
        if version(name)!=pin:sys.exit(1)
except PackageNotFoundError:sys.exit(1)
"""
if subprocess.call([exe, "-I", "-c", check]):
    print("Installing pinned wheels from PyPI…", flush=True)
    run(
        exe,
        "-I",
        "-m",
        "pip",
        "--isolated",
        "--require-virtualenv",
        "install",
        "--only-binary=:all:",
        "--index-url",
        "https://pypi.org/simple",
        "-r",
        "requirements.txt",
    )
    run(exe, "-I", "-c", check)
run(exe, "-m", "pip", "check")
print("Opening TephiPair…", flush=True)
run(exe, "smoke.py" if "--smoke" in sys.argv else "app.py")
