# Copyright 2026 Saif Obaid Saif AlDarmaki
# SPDX-License-Identifier: Apache-2.0
"""Prepare the source edition without touching the system Python."""

import os
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from queue import Queue, Empty
from tkinter import ttk

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
PY = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
READY = ENV / ".tephipair-ready"
CHECK = """
import sys
from importlib.metadata import version, PackageNotFoundError
if sys.version_info[:2] != (3, 12) or sys.prefix == sys.base_prefix:
    sys.exit(2)
try:
    for line in open("requirements.txt"):
        name, pin = line.strip().split("==")
        if version(name) != pin:
            sys.exit(1)
except PackageNotFoundError:
    sys.exit(1)
"""
SMOKE = "--smoke" in sys.argv
EVENTS = Queue()


def progress(step, message):
    print(f"[{step}/5] {message}", flush=True)
    EVENTS.put((step, message))


def install():
    try:
        progress(1, "Checking Python 3.12 and Tk")
        progress(2, "Preparing the local environment")
        if not PY.exists():
            subprocess.run([sys.executable, "-I", "-m", "venv", ENV], check=True)
        progress(3, "Checking scientific packages")
        result = subprocess.call([PY, "-I", "-c", CHECK])
        if result not in (0, 1):
            raise RuntimeError(
                "Incompatible environment. Extract into a fresh directory."
            )
        if result or "--repair" in sys.argv:
            progress(4, "Installing packages from PyPI. Keep this window open.")
            subprocess.run(
                [
                    PY,
                    "-I",
                    "-m",
                    "pip",
                    "--isolated",
                    "--require-virtualenv",
                    "--disable-pip-version-check",
                    "install",
                    "--only-binary=:all:",
                    "--index-url",
                    "https://pypi.org/simple",
                    *(["--force-reinstall"] if "--repair" in sys.argv else []),
                    "-r",
                    "requirements.txt",
                ],
                check=True,
            )
        progress(5, "Verifying the installation")
        subprocess.run([PY, "-I", "-c", CHECK], check=True)
        subprocess.run([PY, "-I", "-m", "pip", "check"], check=True)
        subprocess.run(
            [
                PY,
                "-I",
                "-c",
                "import tkinter, metpy.calc, matplotlib.backends.backend_tkagg, PIL, platformdirs",
            ],
            check=True,
        )
        READY.write_text("Ready\n")
        EVENTS.put(("done", ""))
    except Exception as exc:
        EVENTS.put(("error", str(exc)))


def wizard():
    window = tk.Tk()
    window.title("TephiPair setup")
    window.resizable(False, False)
    tk.Label(
        window,
        text="TephiPair   /   Saif AlDarmaki productions",
        font=("Arial", 14, "bold"),
        fg="white",
        bg="#102d42",
        padx=30,
        pady=20,
    ).pack(fill="x")
    frame = ttk.Frame(window, padding=22)
    frame.pack(fill="both")
    status = ttk.Label(frame, text="Preparing your workspace", wraplength=430)
    status.pack(anchor="w")
    bar = ttk.Progressbar(frame, length=430, maximum=5)
    bar.pack(pady=16)
    demo = tk.BooleanVar(value=True)
    ttk.Checkbutton(
        frame, text="Explore synthetic soundings after setup", variable=demo
    ).pack(anchor="w")
    button = ttk.Button(frame, text="Setting up…", state="disabled")
    button.pack(anchor="e", pady=(14, 0))
    window.protocol("WM_DELETE_WINDOW", lambda: None)
    finished = False

    def poll():
        nonlocal finished
        try:
            step, message = EVENTS.get_nowait()
        except Empty:
            window.after(100, poll)
            return
        if step in ("done", "error"):
            finished = step == "done"
            bar["value"] = 5 if finished else 0
            status.configure(
                text="Ready to explore"
                if finished
                else "Setup failed. Check internet access and write permissions, then restart. See the terminal for details."
            )
            if not finished:
                print(message, file=sys.stderr)
            button.configure(
                state="normal",
                text="Launch TephiPair" if finished else "Close",
                command=window.destroy,
            )
            window.protocol("WM_DELETE_WINDOW", window.destroy)
            if SMOKE:
                window.after(100, button.invoke)
            return
        status.configure(text=f"{step} of 5   {message}")
        bar["value"] = step - 1
        window.after(100, poll)

    threading.Thread(target=install, daemon=True).start()
    poll()
    window.mainloop()
    if not finished:
        raise SystemExit(1)
    return demo.get()


if __name__ == "__main__":
    os.chdir(ROOT)
    if sys.version_info[:2] != (3, 12):
        sys.exit("Python 3.12 is required.")
    ready = READY.exists() and PY.exists() and "--repair" not in sys.argv
    demo = False
    if not ready or subprocess.call([PY, "-I", "-c", CHECK]):
        demo = wizard()
    args = ["smoke.py"] if SMOKE else ["app.py"] + (["--demo"] if demo else [])
    sys.exit(subprocess.call([PY, *args]))
