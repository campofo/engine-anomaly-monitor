@echo off
REM ============================================================================
REM  IoT Engine Anomaly Monitoring - Windows launcher
REM  Double-click this file, or run it from a Command Prompt in the project root.
REM  It sets up a Python virtual environment on first run, then shows a menu.
REM ============================================================================
setlocal enabledelayedexpansion
cd /d "%~dp0"

REM --- Locate a Python interpreter (prefer the py launcher) --------------------
set "PY="
where py  >nul 2>&1 && set "PY=py -3"
if not defined PY ( where python >nul 2>&1 && set "PY=python" )
if not defined PY (
    echo [ERROR] Python 3 was not found on PATH.
    echo         Install it from https://www.python.org/downloads/ and tick
    echo         "Add python.exe to PATH", then run this script again.
    pause
    exit /b 1
)

set "VENV_PY=.venv\Scripts\python.exe"

REM --- Create the virtual environment on first run ----------------------------
if not exist "%VENV_PY%" (
    echo [setup] Creating virtual environment in .venv ...
    %PY% -m venv .venv
    if errorlevel 1 ( echo [ERROR] Could not create the venv. & pause & exit /b 1 )
)

REM --- Install dependencies once (marker file avoids reinstalling every run) ---
if not exist ".venv\.deps_installed" (
    echo [setup] Installing dependencies ^(first run only, may take a minute^) ...
    "%VENV_PY%" -m pip install --upgrade pip
    "%VENV_PY%" -m pip install -r requirements-backend.txt -r requirements-ml.txt -r requirements-dashboard.txt
    if errorlevel 1 ( echo [ERROR] Dependency install failed. & pause & exit /b 1 )
    echo installed> ".venv\.deps_installed"
)

:menu
echo.
echo ===============================================================
echo   IoT Engine Anomaly Monitoring
echo ===============================================================
echo   [1]  Dashboard          (open the live monitoring dashboard)
echo   [2]  Simulator demo     (run firmware vs synthetic signals, no hardware)
echo   [3]  Capture from ESP32  (log real telemetry to backend\out\real_normal.csv)
echo   [4]  Rebuild ML results  (build dataset + train + figures)
echo   [5]  Offline dashboard test (no browser)
echo   [6]  Push firmware to ESP32 (upload firmware\ over USB via mpremote)
echo   [0]  Quit
echo ===============================================================
set "choice="
set /p "choice=Choose an option: "

if "%choice%"=="1" goto dashboard
if "%choice%"=="2" goto sim
if "%choice%"=="3" goto capture
if "%choice%"=="4" goto ml
if "%choice%"=="5" goto feedtest
if "%choice%"=="6" goto flash
if "%choice%"=="0" goto end
echo Invalid choice.
goto menu

:dashboard
echo.
if not exist "ml\out\model.joblib" (
    echo [setup] No trained model found - building one first...
    "%VENV_PY%" -m ml.build_dataset
    "%VENV_PY%" -m ml.make_results
)
echo [run] Starting the dashboard. A browser tab will open; press Ctrl+C here to stop.
"%VENV_PY%" -m streamlit run dashboard\app.py
goto menu

:sim
echo.
echo [run] Running the desktop simulator (synthetic normal + abnormal windows)...
"%VENV_PY%" sim\run_sim.py
pause
goto menu

:capture
echo.
set "broker="
set /p "broker=Broker IP (the PC running Mosquitto, e.g. 192.168.0.200): "
if "%broker%"=="" ( echo No IP entered. & goto menu )
echo [run] Capturing telemetry from %broker% -^> backend\out\real_normal.csv
echo        Press Ctrl+C to stop when you have enough windows.
"%VENV_PY%" -m backend.subscriber --broker %broker% --out backend\out\real_normal.csv
goto menu

:ml
echo.
echo [run] Building dataset and training the anomaly detector...
"%VENV_PY%" -m ml.build_dataset
if errorlevel 1 ( echo [ERROR] build_dataset failed. & pause & goto menu )
"%VENV_PY%" -m ml.make_results
pause
goto menu

:feedtest
echo.
echo [run] Offline dashboard smoke test...
"%VENV_PY%" -m dashboard.test_feed
pause
goto menu

:flash
echo.
echo [setup] Ensuring the flashing tools (mpremote, esptool) are installed...
"%VENV_PY%" -m pip install --quiet mpremote esptool
echo.
echo Serial devices currently detected:
"%VENV_PY%" -m mpremote devs
echo.
set "port="
set /p "port=ESP32 COM port (e.g. COM3): "
if "%port%"=="" ( echo No port entered. & goto menu )
echo.
echo [run] Uploading firmware\ to %port% ...
"%VENV_PY%" -m mpremote connect %port% fs cp -r firmware/. :
if errorlevel 1 (
    echo [ERROR] Upload failed. Check the COM port, the USB cable, and that no
    echo         other program (serial monitor, Thonny) is holding the port.
    pause
    goto menu
)
echo [run] Resetting the board so it runs the new code...
"%VENV_PY%" -m mpremote connect %port% reset
echo Done. The ESP32 will reconnect to Wi-Fi and start publishing.
pause
goto menu

:end
echo Bye.
endlocal
