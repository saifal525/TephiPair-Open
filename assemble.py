# Copyright 2026 Saif Obaid Saif AlDarmaki
# SPDX-License-Identifier: Apache-2.0
"""Assemble from a pristine pinned standalone installation with pip report."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tarfile


runtime, licenses, extra, report, output = map(Path, sys.argv[1:])
windows = os.name == "nt"
name = "Windows" if windows else "Linux"
dest = output / "TephiPair"
dest.mkdir(parents=True)
items = json.loads(report.read_text(encoding="utf8"))["install"]
packages = {}
for item in items:
    data = item["download_info"]
    assert data["url"].startswith("https://files.pythonhosted.org/")
    packages[item["metadata"]["name"].lower()] = dict(
        version=item["metadata"]["version"],
        wheel=data["url"],
        sha256=data["archive_info"]["hashes"]["sha256"],
    )
assert {line.lower() for line in Path("requirements.txt").read_text().splitlines()} == {
    key + "==" + entry["version"].lower() for key, entry in packages.items()
}
(dest / "portable.json").write_text(json.dumps(packages, indent=2), encoding="utf8")
for f in [
    "app.py",
    "profiles.py",
    "smoke.py",
    "demo.py",
    "portable.py",
    "test_profiles.py",
    "GUIDE.md",
    "README.md",
    "NOTICE",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "CITATION.cff",
    "requirements.txt",
    "workstation.png",
    "same-cycle.png",
    "contrast.png",
    "Start-TephiPair.bat" if windows else "start-tephipair.sh",
]:
    shutil.copy2(f, dest / f)
for station in ("Alpha", "Bravo"):
    subdir = Path("examples/Soundings") / ("Synthetic " + station)
    (dest / subdir).mkdir(parents=True)
    for date in ("20260101", "20260102"):
        for hour in ("0000", "1200"):
            path = subdir / f"{date}_{hour}Z.csv"
            shutil.copy2(path, dest / path)
shutil.copytree(licenses, dest / "licenses/python")
shutil.copytree(extra, dest / "licenses/components")
if not windows:
    (dest / "start-tephipair.sh").chmod(0o755)


def ignore(folder, names):
    relative = Path(folder).relative_to(runtime).as_posix()
    skip = set()
    for n in names:
        if n in (
            "__pycache__",
            "Scripts",
            "include",
            "libs",
            "pkgconfig",
            "ensurepip",
        ) or n.endswith((".pyc", ".pyo", ".pdb", ".log")):
            skip.add(n)
        if n.lower().startswith(("vcruntime", "msvcp140", "libquadmath-")):
            skip.add(n)
        if relative == "." and n == "share":
            skip.add(n)
        if relative == "bin" and n not in ("python3", "python3.12", "python"):
            skip.add(n)
        if n in ("test", "tests") and (Path(folder) / n).is_dir():
            skip.add(n)
        if relative.endswith("site-packages") and (n == "pip" or n.startswith("pip-")):
            skip.add(n)
    return skip


shutil.copytree(runtime, dest / "python", ignore=ignore, symlinks=True)
for p in dest.rglob("*"):
    if p.is_symlink():
        assert (
            not os.path.isabs(os.readlink(p))
            and p.resolve().is_relative_to(dest.resolve())
            and p.exists()
        ), p
    if p.is_file():
        data = p.read_bytes().lower()
        for term in [str(runtime.resolve()), str(Path.cwd()), str(Path.home())]:
            assert (
                term.lower().encode() not in data
                and term.lower().encode("utf-16le") not in data
            ), p
archive = output / ("TephiPair-" + name + "-x64-Portable")
if windows:
    result = shutil.make_archive(str(archive), "zip", output, "TephiPair")
else:

    def clean(info):
        info.uid = info.gid = 0
        info.uname = info.gname = ""
        return info

    result = str(archive) + ".tar.gz"
    with tarfile.open(result, "w:gz", compresslevel=5) as t:
        t.add(dest, arcname="TephiPair", filter=clean)
print(result, hashlib.sha256(Path(result).read_bytes()).hexdigest())
