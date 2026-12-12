# Copyright 2026 Saif Obaid Saif AlDarmaki
# SPDX-License-Identifier: Apache-2.0
from pathlib import Path
import math


def generate(base):
    for station in ["Alpha", "Bravo"]:
        root = base / ("Synthetic " + station)
        root.mkdir(parents=True, exist_ok=True)
        for i, when in enumerate(
            ["20260101_0000", "20260101_1200", "20260102_0000", "20260102_1200"]
        ):
            lines = [
                "pressure_hPa,temperature_C,dewpoint_C,height_m,windDirection_deg,windSpeed_kt"
            ]
            z = 0
            t = 0.0
            for p in range(1000, 74, -25):
                if p != 1000:
                    z += 29.27 * (t + 273.15) * math.log((p + 25) / p)
                dry = station == "Bravo"
                t = (
                    max(-61, 30 + i - 7 * z / 1000)
                    if not dry
                    else max(-55, 21 + i - 6 * z / 1000 - 10 * max(0, 1 - z / 650))
                )
                if z > 15000:
                    t += 0.002 * (z - 15000)
                td = t - (15 if dry else 4 + i % 2) - min(16, z / 750)
                lines.append(
                    f"{p},{t:.2f},{td:.2f},{z:.1f},{(130 + 80 * dry + z / 115 + i * 8) % 360:.1f},{6 + z / (360 if dry else 245):.1f}"
                )
            (root / (when + "Z.csv")).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    generate(Path("examples/Soundings"))
