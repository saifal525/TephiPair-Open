# TephiPair

**An open-source atmospheric sounding visualization and comparison toolkit.**

[![License](https://img.shields.io/badge/license-Apache%202.0-176675)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.12-245181)
[![Test](https://github.com/saifal525/TephiPair-Open/actions/workflows/test.yml/badge.svg)](https://github.com/saifal525/TephiPair-Open/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/saifal525/TephiPair-Open?include_prereleases)](https://github.com/saifal525/TephiPair-Open/releases)

Compare the vertical structure of two soundings on a common diagram, inspect observed levels and see how parcel choice changes stability estimates. This source beta is for teaching and exploratory research.

![Two synthetic profiles in TephiPair](workstation.png)

[Windows portable](https://github.com/saifal525/TephiPair-Open/releases/download/v1.0.0-beta.3/TephiPair-Windows-x64-Portable.zip) · [Linux portable](https://github.com/saifal525/TephiPair-Open/releases/download/v1.0.0-beta.3/TephiPair-Linux-x64-Portable.tar.gz) · [Source setup](#source-setup)

## What can you learn from a sounding?

[Follow the illustrated demo and glossary](GUIDE.md) or open **Guide** in the app, even offline. Try a short lab on how the choice of comparison time changes the interpretation of atmospheric instability.

| Compare yesterday at the same hour | Compare two stations at the same time |
| --- | --- |
| ![Daily CAPE differences](same-cycle.png) | ![Moisture and inversion contrast](contrast.png) |
| At Synthetic Alpha the change in CAPE reverses sign when the reference shifts from 12 to 24 hours earlier. | Contrast a dry low-level inversion at Bravo with a warm, moist profile at Alpha. |

## Download and launch

[Download Beta 3](https://github.com/saifal525/TephiPair-Open/releases/tag/v1.0.0-beta.3) and extract into a **new writable folder**. Choose one edition. Neither requires a cloud account. Verify the archive with SHA256SUMS.txt before opening it.

| Computer | Portable download | How to open |
| --- | --- | --- |
| Windows x64 | [Windows ZIP](https://github.com/saifal525/TephiPair-Open/releases/download/v1.0.0-beta.3/TephiPair-Windows-x64-Portable.zip) | Extract all, open TephiPair and double-click Start-TephiPair.bat. |
| Ubuntu 24.04 x86-64 | [Linux tar.gz](https://github.com/saifal525/TephiPair-Open/releases/download/v1.0.0-beta.3/TephiPair-Linux-x64-Portable.tar.gz) | Extract in your home directory. In the TephiPair folder run `sh start-tephipair.sh`. |

Both portable archives include Python, Tk, the pinned scientific libraries, the guide and the synthetic data. They run offline without pip or a setup wizard. Keep the extracted files together. Use a desktop session. These unsigned application bundles still need standard operating system libraries. Windows needs the [Microsoft Visual C++ x64 runtime](https://aka.ms/vs/17/release/vc_redist.x64.exe). Ubuntu needs libquadmath0 and an X11 or XWayland display. The first run creates local library aliases in the extracted folder. If the launcher reports a missing system library, install it through the system vendor or use the source edition.

## Source setup

1. [Download the source ZIP](https://github.com/saifal525/TephiPair-Open/releases/download/v1.0.0-beta.3/TephiPair-Source.zip) and extract it. Use a different folder from the portable edition.
2. Start the same launcher as above. On macOS install Python 3.12 with Tk first and run `sh start-tephipair.sh`.
3. If Python 3.12 with Tk is missing on Windows x64 or Linux x86-64, the launcher asks before downloading a pinned [Astral standalone Python](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211) from GitHub. It verifies SHA-256 before extraction into .runtime. You can decline and install Python yourself. The wizard creates .venv, checks the packages, downloads missing versions from PyPI, then verifies imports. Select **Launch TephiPair**. Future launches check installed versions locally and skip the wizard when ready. Run the source launcher with `--repair` to reinstall damaged packages. No global Python settings are changed.

## Explore the demo

1. Choose **Explore Demo Soundings** or **Open Soundings Folder** (Ctrl+O).
2. Select Synthetic Alpha for a moist convective atmosphere or Synthetic Bravo for a dry low-level inversion. Both are fictional. [demo.py](demo.py) generates all eight profiles mathematically.
3. Select dates and UTC times for A and B. Try **Same cycle** for exactly 24 hours earlier. **Previous** uses the last available observation before the latest. A missing match leaves B blank. **Manual** lets you change either time. **Single** hides the comparison. **Cross station** enables a separate B station.
4. Switch between Skew-T and tephigram. Hover near a black temperature trace for the closest level. Drag along it with pan and zoom off to start a parcel at a measured level. Choose a parcel preset to reset. Scroll the diagnostic table to see A minus B. **Swap** reverses the difference.
5. Use **Export charts** for 300 dpi PNG, SVG or PDF of the current view. Choose Single for one chart. **Diagnostics CSV** writes the displayed values to a new file.

## Linux source prerequisites

Use the same source ZIP on Linux. Extract it into a writable directory in your home folder. Open a terminal there. On Ubuntu 24.04, if the Python desktop components are missing, install them with your package manager.

```sh
sudo apt install python3.12 python3-tk python3-venv
```

Then run as your normal user in a graphical session.

```sh
sh start-tephipair.sh
```

The source edition first launch needs internet access. The second can run offline. Use a separate extraction for each operating system because virtual environments are platform-specific. The optional local download requires curl, tar and sha256sum. On other distributions install Python 3.12 with Tk and venv from your distribution first.

## Organize local profiles

```text
Soundings/
  Alpine Ridge/
    2026/January/20260101_0000Z.csv
    2026/January/20260102_0000Z.csv
  Lake View/
    20260102_1200Z.txt
```

Select Alpine Ridge alone or choose Soundings to discover both stations. Auto treats year folders as date partitions. Settings lets you force a single folder or first-level station subfolders. Distinct station metadata separates observations within a folder. Use separate folders for distinct locations without identifiers. Duplicate observation times within a station are excluded. Refresh with F5 after edits. Review **Scan report** for rejected inputs.

## Input contract

One observation per UTF-8 CSV, TSV or TXT file up to 8 MB. Use commas, semicolons, tabs or whitespace. A minimal file named 20260102_1200Z.csv could contain

```csv
pressure_hPa,temperature_C,dewpoint_C,height_m,windDirection_deg,windSpeed_kt
1000,20,13,100,170,10
925,15,10,750,190,15
850,10,4,1450,210,20
```

Pressure and temperature are required at every level. Use pressure_Pa, temperature_K, dewpoint_K, height_ft or windSpeed_ms for alternative units. Supply u_ms and v_ms as eastward and northward wind components, or direction from true north in degrees and speed. RH is percent and can supply a missing dewpoint. Optional columns include station_id, latitude, longitude and timestamp (ISO 8601 with explicit offset). Timestamps take precedence over names. Without timestamps use YYYYMMDD_HHZ or YYYYMMDD_HHMMZ. Missing optional fields can be empty or -9999. Use consistent units throughout.

Classic Wyoming fixed-width text requires seven-character fields beginning PRES HGHT TEMP DWPT RELH MIXR DRCT SKNT, a unit row, separator, data and Observation time in YYMMDD/HHMM. Tested with synthetic fixtures only. Raw coded bulletins, compressed inputs, IGRA, NetCDF and BUFR are outside this beta.

For custom headers, close the app and add a top-level "mapping" object to preferences.json, for example `{"mapping":{"Air":"temperature_C","Barometer":"pressure_Pa"}}`. Only map known units. Settings live under the platform user configuration directory for TephiPair (usually %LOCALAPPDATA% on Windows). Reset and close clears preferences. Recent folders and an index of paths, timestamps, file sizes and station metadata remain local. Clear recent folders removes this index. There is no upload, server or analytics. Exports may identify your stations.

## Interpreting calculations

- Levels are sorted by descending pressure. The surface parcel uses the first reported level. Mixed uses a 100 hPa mixed parcel with the interior layer removed for ascent. Most unstable searches the bottom 300 hPa for maximum equivalent potential temperature. Dragging overrides the preset on one panel.
- [MetPy thermodynamics](https://unidata.github.io/MetPy/latest/api/thermo.html) supplies dry and moist ascent, LCL, LFC, equilibrium level, CAPE, CIN and lifted index. Energy requires both free convection and equilibrium within the profile. Missing moisture or a pressure gap over 125 hPa suppresses moisture diagnostics. A dash means insufficient coverage, no resolved crossing or calculation failure. It does not imply zero.
- K, Total Totals and Showalter use standard pressure levels with MetPy interpolation inside coverage. Precipitable water integrates only the sampled column. Bulk shear is the vector difference magnitude between endpoints. Mean lapse is the endpoint temperature decrease per kilometre. Inversion max is the largest adjacent warming. Freezing height is the first downward temperature crossing, linear in reported height.
- A and B are processed independently. Compare their covered depths before interpreting column differences. The dashed overlay in Settings shows the other temperature profile at its own levels. The tephigram rotates temperature and scaled log potential temperature with reference pressure 1000 hPa and exponent 2/7. Wind barbs are thinned for readability.
- See the [MetPy LCL example](https://unidata.github.io/MetPy/latest/api/generated/metpy.calc.lcl.html) and [parcel profile documentation](https://unidata.github.io/MetPy/latest/api/generated/metpy.calc.parcel_profile.html). Regression checks include a published LCL and hand-calculated stability, wind and height examples. Independent validation across real archives remains future work.

## Troubleshooting and manual setup

Windows x64 is the local development platform. Linux desktop smoke tests cover Ubuntu 24.04 under WSLg and source CI uses Xvfb. macOS receives core tests. Use a desktop session with Tk. On Linux install the matching Tk and venv components from your distribution. A large first scan can take time. If a folder moves, open its new location. If setup fails, check Python 3.12, internet access on first launch, free space and write permissions. A fresh extraction avoids a stale virtual environment.

```sh
python -m venv .venv
# Windows command prompt
.venv\Scripts\activate
# Alternatively on macOS or Linux use source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python app.py
```

## Authorship and reuse

[Saif Obaid Saif AlDarmaki](https://github.com/saifal525) · [Citation](CITATION.cff) · [Apache License 2.0](LICENSE) · [Third-party software](THIRD_PARTY_NOTICES.md)

**Saif AlDarmaki productions** · Copyright © 2026 Saif Obaid Saif AlDarmaki. See [NOTICE](NOTICE). When redistributing, preserve applicable notices, include the Apache 2.0 license and identify changed files as required by Section 4. The license does not grant permission to imply endorsement.

Cite the version and your sounding source separately. See [contributing](CONTRIBUTING.md), [community standards](CODE_OF_CONDUCT.md), [security](SECURITY.md) and [changes](CHANGELOG.md).
