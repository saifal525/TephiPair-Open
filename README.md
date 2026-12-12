# TephiPair

**An open-source atmospheric sounding visualization and comparison toolkit.**

[![License](https://img.shields.io/badge/license-Apache%202.0-176675)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.12-245181)
[![Test](https://github.com/saifal525/TephiPair-Open/actions/workflows/test.yml/badge.svg)](https://github.com/saifal525/TephiPair-Open/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/saifal525/TephiPair-Open?include_prereleases)](https://github.com/saifal525/TephiPair-Open/releases)

Compare the vertical structure of two soundings on a common diagram, inspect observed levels and see how parcel choice changes stability estimates. This source beta is for teaching and exploratory research.

![Two synthetic profiles in TephiPair](workstation.png)

## Start here

1. [Download source](https://github.com/saifal525/TephiPair-Open/archive/refs/heads/main.zip) or choose a [versioned release](https://github.com/saifal525/TephiPair-Open/releases).
2. Extract the entire ZIP into a writable folder. Install 64-bit [Python 3.12](https://www.python.org/downloads/) with Tcl/Tk and pip. A portable executable is not included.
3. On Windows double-click **Start-TephiPair.bat**. On macOS or Linux run `sh start-tephipair.sh` from the extracted folder. First launch creates a local .venv and installs pinned packages from PyPI. Later launches check installed versions locally.
4. Choose **Explore Demo Soundings** or **Open Soundings Folder** (Ctrl+O).
5. Select Synthetic Alpha for a moist convective atmosphere or Synthetic Bravo for a dry low-level inversion. Both are fictional. [demo.py](demo.py) generates all eight profiles mathematically.
6. Select dates and UTC times for A and B. Try **Same cycle** for exactly 24 hours earlier. **Previous** uses the last available observation before the latest. A missing match leaves B blank. **Manual** lets you change either time. **Single** hides the comparison. **Cross station** enables a separate B station.
7. Switch between Skew-T and tephigram. Hover near a black temperature trace for the closest level. Drag along it with pan and zoom off to start a parcel at a measured level. Choose a parcel preset to reset. Scroll the diagnostic table to see A minus B. **Swap** reverses the difference.
8. Use **Export charts** for 300 dpi PNG, SVG or PDF of the current view. Choose Single for one chart. **Diagnostics CSV** writes the displayed values to a new file.

## Organize local profiles

```text
Soundings/
  Alpine Ridge/
    2026/January/20260101_0630Z.csv
    2026/January/20260102_0630Z.csv
  Lake View/
    20260102_1815Z.txt
```

Select Alpine Ridge alone or choose Soundings to discover both stations. Auto treats year folders as date partitions. Settings lets you force a single folder or first-level station subfolders. Distinct station metadata separates observations within a folder. Use separate folders for distinct locations without identifiers. Duplicate observation times within a station are excluded. Refresh with F5 after edits. Review **Scan report** for rejected inputs.

## Input contract

One observation per UTF-8 CSV, TSV or TXT file up to 8 MB. Use commas, semicolons, tabs or whitespace. A minimal file named 20260102_1815Z.csv could contain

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

Windows x64 is the local development platform. Linux and macOS are compatibility targets. Use a desktop session with Tk. On Linux install the matching Tk and venv components from your distribution. A large first scan can take time. If a folder moves, open its new location. If setup fails, check Python 3.12, internet access on first launch, free space and write permissions. A fresh extraction avoids a stale virtual environment.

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

Cite the version and your sounding source separately. See [contributing](CONTRIBUTING.md), [community standards](CODE_OF_CONDUCT.md), [security](SECURITY.md) and [changes](CHANGELOG.md).
