@echo off
REM MyTutor AI starten (Windows). Doppelklick auf diese Datei.
cd /d "%~dp0\.."
python -m pip install -q -r app\requirements.txt
python -m streamlit run app\app.py
pause
