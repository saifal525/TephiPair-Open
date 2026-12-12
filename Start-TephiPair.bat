@echo off
setlocal
cd /d "%~dp0"
echo Saif AlDarmaki productions
if exist portable.json goto portable
if exist .runtime\python\python.exe goto local
if "%TEPHIPAIR_LOCAL_RUNTIME%"=="1" goto offer
py -3.12 -I -c "import tkinter,ensurepip,venv" >nul 2>&1
if not errorlevel 1 (
  py -3.12 -I bootstrap.py %*
  goto result
)
python -I -c "import tkinter,ensurepip,venv,sys;sys.exit(sys.version_info[:2]!=(3,12))" >nul 2>&1
if not errorlevel 1 (
  python -I bootstrap.py %*
  goto result
)
:offer
echo Python 3.12 with Tk is required.
choice /C YN /N /M "Download a verified Astral Python runtime into this folder (23 MB) [Y/N]? "
if errorlevel 2 exit /b 1
if not errorlevel 1 exit /b 1
echo Downloading from github.com/astral-sh/python-build-standalone ...
set "stage=.setup-%RANDOM%-%RANDOM%"
mkdir "%stage%" || goto failed
curl.exe --fail --location --proto "=https" --retry 3 -o "%stage%\runtime.tgz" "https://github.com/astral-sh/python-build-standalone/releases/download/20261211/cpython-3.12.16%%2B20261211-x86_64-pc-windows-msvc-install_only_stripped.tar.gz" || goto failed
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; if ([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes([IO.Path]::Combine($env:stage,'runtime.tgz')))).Replace('-','') -ne '7e10570ab4d0c7b21560f86ddf8b2214f4192a9ec4428c57b8250adab68755cd') {exit 1}" || goto failed
tar.exe -xzf "%stage%\runtime.tgz" -C "%stage%" || goto failed
mkdir .runtime || goto failed
move "%stage%\python" .runtime\ >nul || goto failed
del "%stage%\runtime.tgz"
rmdir "%stage%"
:local
.runtime\python\python.exe -I bootstrap.py %*
goto result
:portable
for %%F in (msvcp140.dll vcruntime140.dll vcruntime140_1.dll) do if not exist "%SystemRoot%\System32\%%F" goto missing
python\python.exe -I -B portable.py %*
:result
if not errorlevel 1 exit /b 0
:failed
echo Launch failed. Check permissions and README.md for troubleshooting.
pause
exit /b 1
:missing
echo Install Microsoft Visual C++ x64 from https://aka.ms/vs/17/release/vc_redist.x64.exe then try again.
pause
exit /b 1
