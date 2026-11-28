@echo off
setlocal
set "PYTHONPATH=%~dp0src"
set "PYTHONUTF8=1"
if exist "%~dp0.venv\Scripts\python.exe" goto use_project
if defined VIRTUAL_ENV goto use_python
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 -m config30 %*
exit /b %errorlevel%
:use_project
"%~dp0.venv\Scripts\python.exe" -m config30 %*
exit /b %errorlevel%
:use_python
python -m config30 %*
exit /b %errorlevel%
