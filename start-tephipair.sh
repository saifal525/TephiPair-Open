#!/bin/sh
set -eu
cd "$(dirname "$0")"
echo 'Saif AlDarmaki productions'
if [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
    echo 'Open a terminal in a graphical desktop session.'
    exit 1
fi
if [ -f portable.json ]; then
    exec ./python/bin/python3 -I -B portable.py "$@"
fi
if [ -x .runtime/python/bin/python3 ]; then
    exec .runtime/python/bin/python3 -I bootstrap.py "$@"
fi
if [ "${TEPHIPAIR_LOCAL_RUNTIME:-0}" != 1 ] && python3.12 -I -c 'import tkinter, ensurepip, venv' 2>/dev/null; then
    exec python3.12 -I bootstrap.py "$@"
fi
if [ "$(uname -sm)" != 'Linux x86_64' ]; then
    echo 'Please install Python 3.12 with Tk and venv for this platform.'
    exit 1
fi
echo 'Python 3.12 with Tk is needed. Download a verified Astral Python runtime into this folder (~31 MB)?'
printf 'Continue [y/N] '
read -r answer || exit 1
case "$answer" in y|Y|yes|YES) ;; *) exit 1;; esac
for cmd in curl tar sha256sum; do
    command -v "$cmd" >/dev/null || { echo "Install $cmd using your package manager."; exit 1; }
done
tmp=$(mktemp -d ./.setup-XXXXXXXX)
echo 'Downloading Python from github.com/astral-sh/python-build-standalone ...'
curl --fail --location --proto '=https' --retry 3 -o "$tmp/runtime.tgz" 'https://github.com/astral-sh/python-build-standalone/releases/download/20261211/cpython-3.12.16%2B20261211-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz'
echo "cd332a11067f6b347839bc5f88a350b0bc00437a1e1db7629d66e03a7d4fba56  $tmp/runtime.tgz" | sha256sum -c -
tar xzf "$tmp/runtime.tgz" -C "$tmp"
mkdir .runtime
mv "$tmp/python" .runtime/
rm "$tmp/runtime.tgz"
rmdir "$tmp"
exec .runtime/python/bin/python3 -I bootstrap.py "$@"
