@echo off
rem Windows: double-click this file to start Ledger drills.
rem Extra options pass through, e.g. start.bat --lan
cd /d "%~dp0"
where py >nul 2>nul && (set "PY=py -3") || (set "PY=python")
if not exist ".venv\Scripts\python.exe" (
  echo First run: setting up ^(this happens once^)...
  %PY% -m venv .venv || (echo Python 3 is not installed. Install it from python.org, tick "Add to PATH", then run this again. & pause & exit /b 1)
)
if not exist ".venv\.installed" (
  if exist "wheels\*.whl" (
    ".venv\Scripts\python.exe" -m pip install --no-index --find-links wheels -r requirements.txt || (pause & exit /b 1)
  ) else (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt || (pause & exit /b 1)
  )
  type nul > ".venv\.installed"
)
".venv\Scripts\python.exe" run_local.py %*
pause
