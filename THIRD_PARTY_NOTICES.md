# Third-party software

The source edition includes original code, generated teaching data, a screenshot of the running program and documentation. The launchers obtain separate packages from PyPI. No dependency wheels, fonts or runtime binaries are distributed here. See requirements.txt for exact tested versions and installed distribution metadata for the full upstream terms.

| Distribution | Principal license |
|---|---|
| MetPy, NumPy, SciPy, pandas, contourpy, flexcache, flexparser, idna, Pint, pytz, urllib3 | BSD family or MIT (urllib3) |
| charset-normalizer, fonttools, platformdirs, pooch, pyparsing | MIT or MIT-style |
| cycler, kiwisolver | BSD |
| matplotlib | Matplotlib license |
| pillow | MIT-CMU |
| certifi | MPL 2.0 |
| packaging | Apache 2.0 or BSD |
| pyproj | MIT |
| python-dateutil | BSD or Apache 2.0 |
| requests, tzdata, xarray | Apache 2.0 |
| traitlets | BSD |
| typing_extensions | PSF 2.0 |

MetPy is developed by Unidata. The plots use Matplotlib and its default DejaVu typeface. Python and Tcl/Tk are installed separately. Some wheels contain additional software with its own terms, including compiled numerical libraries and geospatial data. See the portable distribution notes below for the binary packages.

## Portable distributions

The portable packages include an unmodified CPython interpreter from Astral python-build-standalone (3.12.16, build 20261211), Tcl/Tk and scientific packages. The Apache license applies to TephiPair. Separate upstream licenses continue to apply to the included dependencies. The accompanying python directory contains CPython's LICENSE.txt, package metadata, notices and license texts in each distribution's .dist-info folder and font licenses in matplotlib/mpl-data. Additional upstream notices are in licenses/python and licenses/components. The portable.json inventory lists the original wheel URLs and their SHA-256 digests.

The runtime was trimmed of development and installation tools, selected tests and caches. Windows uses the host Microsoft runtime. Linux uses the host libquadmath. No host copies of these libraries are included in the published archives. Do not redistribute an already launched directory. Start from a verified original download. NumPy and SciPy include OpenBLAS and GCC runtime components under the terms in their distribution licenses, including the GCC Runtime Library Exception.

This software is based in part on the work of the Independent JPEG Group. This product includes software developed by the FreeType Project (https://www.freetype.org/). This software includes Qhull from C.B. Barber and The Geometry Center. See the Matplotlib and Pillow license texts. PROJ includes EPSG data supplied by the IOGP. See https://epsg.org/terms-of-use.html. Certifi's unmodified Mozilla CA bundle is available in the package in source form under MPL 2.0. See https://pypi.org/project/certifi/2026.11.20/.
