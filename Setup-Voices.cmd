@echo off
setlocal
cd /d "%~dp0"
echo This optional setup downloads the Hindi voice model and Python packages.
if exist ".venv-voice\Scripts\python.exe" goto deps
py -3.12 -m venv .venv-voice
if not errorlevel 1 goto deps
python -c "import sys; sys.exit(0 if sys.version_info[:2] == (3,12) and sys.maxsize > 2**32 else 1)"
if errorlevel 1 goto python
python -m venv .venv-voice
if errorlevel 1 goto fail
:deps
".venv-voice\Scripts\python.exe" -m pip install -r requirements-voice.txt
if errorlevel 1 goto fail
".venv-voice\Scripts\python.exe" -m studio.voices
if errorlevel 1 goto fail
echo OK > ".venv-voice\ready.txt"
echo Done. Close the previous server, then double-click Start.cmd.
pause
exit /b 0
:python
echo Install Python 3.12 x64 alongside your current Python.
echo With the Python Install Manager use py install 3.12 or see python.org.
:fail
echo Voice setup did not finish. Start.cmd still works with recorded audio.
pause
exit /b 1
