# Copyright 2026 Saif Obaid Saif AlDarmaki
# SPDX-License-Identifier: Apache-2.0
"""Run using only the adjacent runtime and host OS libraries."""

import os
import runpy
import sys
import sysconfig
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = Path(sysconfig.get_path("purelib"))


def prepare():
    if Path(sys.prefix).resolve() != (ROOT / "python").resolve():
        sys.exit("Use the launcher in the extracted TephiPair folder.")
    if os.name == "nt":
        # Windows wheels use private aliases for the host C++ runtime.
        source = Path(os.environ["SystemRoot"]) / "System32" / "msvcp140.dll"
        for package, digest in (
            ("numpy", "a4c2229bdc2a2a630acdc095b4d86008"),
            ("pandas", "a4c2229bdc2a2a630acdc095b4d86008"),
            ("pyproj", "7c26614e1d733892c2deac7e245ce115"),
        ):
            alias = SITE / (package + ".libs") / ("msvcp140-" + digest + ".dll")
            if not alias.exists():
                with alias.open("xb") as out:
                    out.write(source.read_bytes())
    else:
        candidates = [
            Path(d) / "libquadmath.so.0"
            for d in ("/usr/lib/x86_64-linux-gnu", "/usr/lib64", "/usr/lib", "/lib64")
        ]
        source = next((p for p in candidates if p.is_file()), None)
        if not source:
            sys.exit("Install libquadmath0 (Ubuntu) or libquadmath (Fedora) and retry.")
        for package, digest in (
            ("numpy", "96973f99-934c22de"),
            ("scipy", "96973f99-934c22de"),
            ("scipy", "828275a7"),
        ):
            alias = SITE / (package + ".libs") / ("libquadmath-" + digest + ".so.0.0.0")
            if not alias.exists():
                alias.symlink_to(source)


if __name__ == "__main__":
    os.chdir(ROOT)
    try:
        prepare()
    except OSError as exc:
        sys.exit(f"Extract the whole archive to a new writable folder and retry. {exc}")
    sys.path.insert(0, str(ROOT))
    if "--smoke" in sys.argv:

        def offline(event, args):
            if event in ("socket.connect", "socket.getaddrinfo"):
                raise RuntimeError("Unexpected network request")

        sys.addaudithook(offline)
    runpy.run_path(
        str(ROOT / ("smoke.py" if "--smoke" in sys.argv else "app.py")),
        run_name="__main__",
    )
