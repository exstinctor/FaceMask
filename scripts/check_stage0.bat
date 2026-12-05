@echo off
setlocal
rem FaceMask - Stage 0 environment check for Windows.
rem   check_stage0.bat          - safe check, camera is NOT opened
rem   check_stage0.bat camera   - also briefly opens the camera and the virtual camera
rem   check_stage0.bat model    - also downloads and verifies the YuNet model (internet needed once)
set PYTHONUTF8=1
cd /d "%~dp0.."
set VPY=.venv-stage0\Scripts\python.exe

echo [1/4] Looking for Python 3.12 ...
py -3.12 --version
if errorlevel 1 goto nopython

echo [2/4] Preparing the environment in .venv-stage0 ...
if not exist %VPY% goto makeenv
%VPY% -c "import sys; sys.exit(0 if sys.version_info[:2]==(3,12) else 1)"
if errorlevel 1 goto makeenv
goto haveenv
:makeenv
echo Creating a fresh environment with Python 3.12 ...
if exist .venv-stage0 rmdir /s /q .venv-stage0
py -3.12 -m venv .venv-stage0
if errorlevel 1 goto fail
:haveenv
%VPY% --version
%VPY% -c "import sys; sys.exit(0 if sys.version_info[:2]==(3,12) else 1)"
if errorlevel 1 goto wrongver

echo [3/4] Installing packages. This can take several minutes, progress is shown below.
%VPY% -m pip install --disable-pip-version-check --default-timeout 60 -r requirements-lock.txt
if errorlevel 1 goto pipfail

echo [4/4] Running the checks ...
set EXTRA=
if /I "%~1"=="camera" set EXTRA=--camera --virtualcam
%VPY% scripts\smoke_stage0.py %EXTRA% > stage0_report.txt 2>&1
if /I "%~1"=="model" %VPY% scripts\verify_model.py --download >> stage0_report.txt 2>&1

chcp 65001 >nul
echo.
echo ===== REPORT =====
type stage0_report.txt
echo.
echo DONE. The report is saved in stage0_report.txt in the FaceMask folder. Send it to Claude.
goto end

:nopython
echo Python 3.12 64-bit was not found.
echo Install it from python.org and tick the box "Add python.exe to PATH", then run this file again.
goto end

:wrongver
echo The environment is not on Python 3.12. Delete the folder .venv-stage0 and run this file again.
goto end

:pipfail
echo Could not install the packages. Check the internet connection and run this file again.
goto end

:fail
echo Could not create the virtual environment.

:end
pause
