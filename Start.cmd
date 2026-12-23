@echo off
setlocal
cd /d "%~dp0"
if exist ".venv-voice\ready.txt" if exist ".venv-voice\Scripts\python.exe" goto voice
if exist ".venv\ready.txt" if exist ".venv\Scripts\python.exe" goto base
echo The first launch downloads the editor dependencies.
python -m venv .venv
if not errorlevel 1 goto deps
py -3 -m venv .venv
if errorlevel 1 goto fail
:deps
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
echo OK > ".venv\ready.txt"
:base
".venv\Scripts\python.exe" -m studio.server
if errorlevel 1 goto fail
exit /b 0
:voice
".venv-voice\Scripts\python.exe" -m studio.server
if errorlevel 1 goto fail
exit /b 0
:fail
echo Check the error above. Use 64-bit Python 3.12 to 3.14 on Windows.
pause
exit /b 1
