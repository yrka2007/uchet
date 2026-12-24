@echo off
chcp 65001 >nul
set VENV=.venv
if not exist %VENV% (
    python -m venv %VENV%
    call %VENV%\Scripts\activate
    pip install pyqt5 psycopg2-binary reportlab
) else (
    call %VENV%\Scripts\activate
)
python main.py
pause