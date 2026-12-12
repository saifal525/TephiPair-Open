# Copyright 2026 Saif Obaid Saif AlDarmaki
# SPDX-License-Identifier: Apache-2.0
import unittest, tempfile
from demo import generate
from profiles import Path, datetime, timedelta, np, scan, parse, pair, stamp, diagnose


class Test(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "Á space"
        generate(self.root)
        self.f = next(self.root.rglob("*.csv"))
        self.rows = parse(self.f)[-1]

    def read(self, body):
        self.f.write_text(body)
        return parse(self.f)[-1]

    def test_multi(self):
        g, e = scan(self.root, {})
        self.assertEqual((len(g), len(e)), (2, 0))
        for r in g.values():
            a, b = pair(r, "Same cycle")
            self.assertEqual(a - b, timedelta(days=1))
            self.assertEqual(pair(r, "Previous")[1].hour, 0)
            self.assertIsNone(pair({a: 1}, "Previous")[1])
            self.assertIsNone(pair(r, "Single")[1])

    def test_utc(self):
        from app import utc_clock

        self.assertEqual(utc_clock(datetime(2026, 1, 1, 12)), "12:00Z")
        self.assertEqual(utc_clock(datetime(2026, 1, 1, 6, 37, 5)), "06:37:05Z")
        self.assertEqual(stamp("20260101_0637Z").minute, 37)

    def test_nested(self):
        sub = self.f.parent / "2026" / "January"
        sub.mkdir(parents=True)
        self.f.rename(sub / self.f.name)
        c = {}
        self.assertEqual(len(scan(self.f.parent, c)[0]), 1)
        self.assertEqual(len(c), 4)
        self.assertEqual(len(scan(sub, c)[0]), 1)

    def test_empty(self):
        self.assertEqual(scan(self.root / "missing", {}), ({}, {}))

    def test_bad(self):
        for s in [
            "",
            "p,t\n1,2",
            "p_hpa,t_c\n0,1\n900,3",
            "p_hpa,t_c\n950,5\n950,8",
            "p_hpa,t_c,td_c\n1000,3,5\n900,3,1",
        ]:
            with self.assertRaises(ValueError):
                self.read(s)
        self.f.write_bytes(b"\xff")
        g, e = scan(self.root, {})
        self.assertEqual(len(e), 1)
        self.assertEqual(sum(map(len, g.values())), 7)

    def test_units(self):
        a = self.read(
            "pressure_pa;temperature_k;height_ft;windDirection_deg;windSpeed_ms\n90000;280;1000;180;1\n100000;290;0;90;10"
        )
        np.testing.assert_allclose(
            [a[0][0], a[0][1], a[1][3], a[0][4]],
            [1000, 16.85, 304.8, -19.438445],
            rtol=1e-6,
        )
        self.assertIsNone(diagnose(a)[0]["CAPE J/kg"])

    def test_rh(self):
        a = self.read(
            "p_hpa\tt_c\trh\tu_ms\tv_ms\n1000\t20\t50\t1\t2\n900\t10\t50\t1\t2"
        )
        self.assertAlmostEqual(a[0][2], 9.26, delta=0.1)

    def test_wyoming(self):
        lines = [
            "PRES HGHT TEMP DWPT RELH MIXR DRCT SKNT",
            "hPa m C C % g/kg deg knot",
            "-----",
        ]
        for p, z in [(1000, 10), (900, 920)]:
            lines.append("".join(f"{v:7}" for v in [p, z, 10, 6, 77, 5, 270, 10]))
        self.assertAlmostEqual(
            self.read("\n".join(lines + ["", "Observation time: 260101/0630"]))[0][4],
            10,
        )

    def test_lcl(self):
        a = [
            [943, 33, 28, 0, 0, 0],
            [850, 26, 20, 800, 3, 4],
            [750, 20, 12, 1800, 6, 8],
        ]
        r = diagnose(a)[0]
        self.assertAlmostEqual(r["LCL hPa"], 877.033549, places=3)
        self.assertEqual(r["Bulk shear kt"], 10)

    def test_indices(self):
        a = [
            [p, t, d, i * 1000, 0, 0]
            for i, (p, t, d) in enumerate(
                [
                    (850, 20, 12),
                    (775, 15, 5),
                    (700, 10, 2),
                    (600, 4, 0),
                    (500, -10, -20),
                ]
            )
        ]
        r = diagnose(a)[0]
        self.assertEqual(r["Total Totals K"], 52)
        self.assertEqual(r["K index °C"], 34)
        self.assertAlmostEqual(r["Freezing m"], 3000 + 4000 / 14)

    def test_parcels(self):
        for mode in ["Mixed", "Surface", "Most unstable"]:
            self.assertIsNotNone(diagnose(self.rows, mode)[1])

    def test_clock(self):
        self.assertEqual(
            stamp("2026-01-01T12:45:00+02:00"), datetime(2026, 1, 1, 10, 45)
        )

    def test_cache(self):
        folder = self.root / "Many"
        folder.mkdir()
        for i in range(1000):
            dt = datetime(2020, 1, 1) + timedelta(hours=i)
            (folder / dt.strftime("%Y%m%d_%HZ.txt")).write_text(
                "p_hpa t_c\n900 12\n800 4"
            )
        c = {}
        scan(folder, c)
        from unittest.mock import patch

        with patch("profiles.parse", side_effect=AssertionError):
            self.assertEqual(len(next(iter(scan(folder, c)[0].values()))), 1000)
