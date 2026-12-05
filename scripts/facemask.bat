@echo off
setlocal
rem FaceMask launcher for Windows.
rem   facemask.bat         - start the application
rem   facemask.bat test    - run the automatic tests
set PYTHONUTF8=1
cd /d "%~dp0.."
set VPY=.venv\Scripts\python.exe
set FRESH=

echo Looking for Python 3.12 ...
py -3.12 --version
if errorlevel 1 goto nopython

if not exist %VPY% goto makeenv
%VPY% -c "import sys; sys.exit(0 if sys.version_info[:2]==(3,12) else 1)"
if errorlevel 1 goto makeenv
goto haveenv
:makeenv
echo Creating the environment in .venv ...
if exist .venv rmdir /s /q .venv
py -3.12 -m venv .venv
if errorlevel 1 goto fail
set FRESH=1
:haveenv

if defined FRESH goto pipfresh
%VPY% -m pip install -q --disable-pip-version-check -r requirements-lock.txt
if errorlevel 1 goto pipfail
goto pipdone
:pipfresh
echo Installing packages for the first time. This can take several minutes, progress is shown below.
%VPY% -m pip install --disable-pip-version-check --default-timeout 60 -r requirements-lock.txt
if errorlevel 1 goto pipfail
:pipdone

set PYTHONPATH=%CD%\src
if /I "%~1"=="test" goto runtests

%VPY% -m facemask
if errorlevel 1 goto apperror
goto end

:runtests
%VPY% -m pytest -q
echo.
echo Tests finished. If anything failed, send the text above to Claude.
pause
goto end

:apperror
echo The application finished with an error. Send the text above to Claude.
pause
goto end

:nopython
echo Python 3.12 64-bit was not found.
echo Install it from python.org and tick the box "Add python.exe to PATH", then run this file again.
pause
goto end

:pipfail
echo Could not install the packages. Check the internet connection and run this file again.
pause
goto end

:fail
echo Could not create the virtual environment.
pause

:end
