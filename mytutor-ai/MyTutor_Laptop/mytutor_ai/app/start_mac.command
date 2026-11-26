#!/bin/bash
# MyTutor AI starten (Mac). Doppelklick auf diese Datei.
cd "$(dirname "$0")/.."
python3 -m pip install -q -r app/requirements.txt
python3 -m streamlit run app/app.py
