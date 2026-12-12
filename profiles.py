# Copyright 2026 Saif Obaid Saif AlDarmaki
# SPDX-License-Identifier: Apache-2.0
"""Read-only sounding catalogue and calculations."""

import re, json, math, csv
from pathlib import Path
from datetime import datetime, timedelta, timezone
import numpy as np
import metpy.calc as mp
from metpy.units import units as u


def stamp(s):
    m = re.search(r"(\d{8})[_-]?(\d\d)(\d\d)?Z?(?!\d)", s)
    if m:
        return datetime.strptime(m[1] + m[2] + (m[3] or "00"), "%Y%m%d%H%M")
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        raise ValueError("Include UTC offset")
    return dt.astimezone(timezone.utc).replace(tzinfo=None)


def wyoming(lines):
    header = next(
        i for i, l in enumerate(lines) if l.split()[:3] == ["PRES", "HGHT", "TEMP"]
    )
    if (
        lines[header + 1].split()[:4] != ["hPa", "m", "C", "C"]
        or "knot" not in lines[header + 1]
    ):
        raise ValueError("Check Wyoming units")
    meta = dict(l.strip().split(": ", 1) for l in lines if ": " in l)
    for l in lines[header + 3 :]:
        if not l.strip() or not l[:7].strip().replace(".", "").isdigit():
            break
        a = [l[i : i + 7].strip() for i in range(0, 56, 7)]
        yield dict(
            pres=a[0],
            hght=a[1],
            temp=a[2],
            dwpt=a[3],
            drct=a[6],
            sknt=a[7],
            station=meta.get("Station identifier", meta.get("Station number", "")),
            utc=datetime.strptime(meta["Observation time"], "%y%m%d/%H%M").isoformat()
            + "Z",
            lat=meta.get("Station latitude", ""),
            lon=meta.get("Station longitude", ""),
        )


def delimited(lines, mapping):
    sep = next((c for c in ",;\t" if c in lines[0]), None)
    rows = csv.reader(lines, delimiter=sep) if sep else (l.split() for l in lines)
    keys = [
        re.sub("[^a-z0-9]", "", mapping.get(k.strip(), k).lower()) for k in next(rows)
    ]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate columns")
    for row in rows:
        if row:
            yield dict(zip(keys, row, strict=True))


def parse(path, mapping=None):
    if path.stat().st_size > 8000000:
        raise ValueError("File exceeds 8 MB")
    lines = path.read_text(encoding="utf-8-sig").strip().splitlines()
    if not lines:
        raise ValueError("Empty file")
    fixed = any(l.split()[:3] == ["PRES", "HGHT", "TEMP"] for l in lines)
    rows = wyoming(lines) if fixed else delimited(lines, mapping or {})
    data = {}
    identities = set()
    for r in rows:
        if not fixed and any(k in r for k in ("pres", "temp", "dwpt", "hght")):
            raise ValueError("Map ambiguous headers to explicit units")

        def val(names, scale=1, offset=0):
            for key in names.split():
                s = r.get(key, "").strip()
                if s.lower() not in ("", "na", "nan", "null", "-9999", "-999", "///"):
                    x = float(s) * scale + offset
                    if not math.isfinite(x):
                        raise ValueError("Nonfinite value")
                    return x

        def alt(a, b):
            return a if a is not None else b

        p = alt(
            val("pres pressurehpa phpa hpa pressuremb"), val("pressurepa ppa pa", 0.01)
        )
        t = alt(
            val("temp temperaturec tempc tc"), val("temperaturek tempk tk", 1, -273.15)
        )
        if p is None or t is None:
            raise ValueError("Require pressure_hPa and temperature_C on every row")
        td = alt(val("dwpt dewpointc tdc"), val("dewpointk tdk", 1, -273.15))
        rh = val("rh relh relativehumidity rhpercent")
        if rh is not None:
            if not 0 < rh <= 100:
                raise ValueError("RH must be in (0,100]")
            if td is None:
                td = min(
                    t, mp.dewpoint_from_relative_humidity(t * u.degC, rh * u.percent).m
                )
        z = alt(val("hght heightm altitudem zm"), val("heightft altitudeft", 0.3048))
        d = val("drct winddirection winddirectiondeg dirdeg")
        s = alt(
            val("sknt windspeedkt speedkt windspeedknots"),
            val("windspeedms speedms", 3600 / 1852),
        )
        x, y = val("ums uwindms", 3600 / 1852), val("vms vwindms", 3600 / 1852)
        if (
            not 0 < p <= 1100
            or p in data
            or not -130 < t < 70
            or td is not None
            and not -150 < td <= t
        ):
            raise ValueError("Invalid or duplicate pressure, temperature or dewpoint")
        if (d is None) != (s is None) or (x is None) != (y is None):
            raise ValueError("Incomplete wind")
        if d is not None:
            if not 0 <= d <= 360 or not 0 <= s <= 300:
                raise ValueError("Invalid wind")
            x, y = -s * math.sin(math.radians(d)), -s * math.cos(math.radians(d))
        if x is not None and math.hypot(x, y) > 300:
            raise ValueError("Invalid components")
        lat, lon = val("latitude lat"), val("longitude lon")
        if abs(lat or 0) > 90 or abs(lon or 0) > 180:
            raise ValueError("Invalid coordinates")
        identities.add(
            (
                r.get("station", r.get("stationid", "")).strip(),
                stamp(
                    r.get("utc")
                    or r.get("timestamp")
                    or r.get("observationtime")
                    or path.stem
                ),
                lat,
                lon,
            )
        )
        data[p] = [p, t, td, z, x, y]
    if len(identities) != 1 or len(data) < 2:
        raise ValueError("Need one observation with at least two levels")
    a = [data[p] for p in sorted(data, reverse=True)]
    heights = [v[3] for v in a if v[3] is not None]
    if any(h >= k for h, k in zip(heights, heights[1:])):
        raise ValueError("Nonascending heights")
    return (*identities.pop(), a)


def scan(root, cache, mapping=None, layout="Auto"):
    groups, errors, new = {}, {}, {}
    for f in root.rglob("*"):
        if (
            f.suffix.lower() not in (".csv", ".txt", ".tsv")
            or not f.is_file()
            or f.is_symlink()
        ):
            continue
        try:
            st = f.stat()
            key = json.dumps([str(f), st.st_size, st.st_mtime_ns, mapping])
            if key in cache:
                record = cache[key]
            else:
                name, dt, lat, lon, _ = parse(f, mapping)
                record = [name, dt.isoformat(), lat, lon]
            new[key] = record
            name, iso, lat, lon = record
            parts = f.relative_to(root).parts
            folder = (
                parts[0]
                if len(parts) > 1
                and (
                    layout == "Subfolders"
                    or layout == "Auto"
                    and not re.fullmatch(r"(?:19|20)\d\d(?:[-_]?\d\d)*", parts[0])
                )
                else root.name
            )
            if (
                len(parts) > 1
                and folder == root.name
                and layout != "Single folder"
                and parts[0] == root.name
            ):
                folder = folder + " (subfolder)"
            label = folder + (" · " + name if name and name != folder else "")
            g = groups.setdefault(label, {})
            dt = datetime.fromisoformat(iso)
            if dt in g:
                errors[str(f)] = "Duplicate time, excluded both observations"
                g[dt] = None
            else:
                g[dt] = f
        except Exception as e:
            errors[str(f.relative_to(root))] = str(e)
    cache.clear()
    cache.update(new)
    return {
        k: {t: v for t, v in g.items() if v}
        for k, g in groups.items()
        if any(g.values())
    }, errors


def pair(g, mode):
    a = max(g)
    b = (
        a - timedelta(days=1)
        if mode == "Same cycle"
        else max(set(g) - {a}, default=None)
    )
    return a, b if b in g and mode != "Single" else None


def diagnose(rows, mode="Surface", start=0):
    p, t, d, z, x, y = np.array(rows, float).T
    out = dict.fromkeys(
        [
            "CAPE J/kg",
            "CIN J/kg",
            "LCL hPa",
            "LFC hPa",
            "EL hPa",
            "LI K",
            "K index °C",
            "Total Totals K",
            "Showalter K",
            "PW mm",
            "Freezing m",
            "Inversion max K",
            "Bulk shear kt",
            "Mean lapse K/km",
        ]
    )

    def calc(k, func):
        try:
            value = float(np.asarray(func()).item())
            if np.isfinite(value):
                out[k] = value
        except (ValueError, IndexError, TypeError, RuntimeError, ArithmeticError):
            pass

    out["Inversion max K"] = float(max(0, np.diff(t).max()))
    calc("Bulk shear kt", lambda: np.hypot(x[-1] - x[0], y[-1] - y[0]))
    calc("Mean lapse K/km", lambda: 1000 * (t[0] - t[-1]) / (z[-1] - z[0]))
    for i in range(len(t) - 1):
        if t[i] >= 0 >= t[i + 1] and t[i] != t[i + 1]:
            calc(
                "Freezing m",
                lambda: z[i] + t[i] * (z[i + 1] - z[i]) / (t[i] - t[i + 1]),
            )
            break
    if len(p) < 3 or not np.isfinite(d).all() or max(np.abs(np.diff(p))) > 125:
        return out, None
    P, T, D = p * u.hPa, t * u.degC, d * u.degC
    calc("PW mm", lambda: mp.precipitable_water(P, D).to("mm").m)
    if p[0] >= 850 and p[-1] <= 500:
        for k, fn in [
            ("K index °C", mp.k_index),
            ("Total Totals K", mp.total_totals_index),
            ("Showalter K", mp.showalter_index),
        ]:
            calc(k, lambda: fn(P, T, D).m)
    try:
        if mode == "Most unstable":
            if p[0] - p[-1] < 300:
                return out, None
            start = int(mp.most_unstable_parcel(P, T, D, depth=300 * u.hPa)[3])
        P, T, D = P[start:], T[start:], D[start:]
        if len(P) < 3:
            return out, None
        a, b = T[0], D[0]
        if mode == "Mixed":
            if P[0] - P[-1] < 100 * u.hPa:
                return out, None
            _, a, b = mp.mixed_parcel(P, T, D, depth=100 * u.hPa)
            keep = np.r_[True, P.m[1:] < P.m[0] - 100]
            P, T, D = P[keep], T[keep].copy(), D[keep].copy()
            T[0], D[0] = a, b
        q = mp.parcel_profile(P, a, b).to("degC")
        lcl = mp.lcl(P[0], a, b)[0]
        if lcl >= P[-1]:
            out["LCL hPa"] = float(lcl.m)
            calc("LFC hPa", lambda: mp.lfc(P, T, D, parcel_temperature_profile=q)[0].m)
            calc("EL hPa", lambda: mp.el(P, T, D, parcel_temperature_profile=q)[0].m)
            if out["EL hPa"] and out["LFC hPa"]:
                c, n = mp.cape_cin(P, T, D, q)
                out.update({"CAPE J/kg": float(c.m), "CIN J/kg": float(n.m)})
        if P[0].m >= 500 >= P[-1].m:
            calc("LI K", lambda: mp.lifted_index(P, T, q).m)
        return out, (P.m, q.m)
    except (IndexError, ValueError, RuntimeError, ArithmeticError):
        return out, None
