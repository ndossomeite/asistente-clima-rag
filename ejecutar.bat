@echo off
cd /d "%~dp0"
if not exist .venv (
    python -m venv .venv
)
call .venv\Scripts\activate
pip install -r requirements.txt
echo.
echo Abre http://127.0.0.1:8000 en el navegador
python run.py
pause
