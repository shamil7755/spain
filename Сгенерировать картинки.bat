@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
python -u tools\gen_images.py --all
if errorlevel 1 pause & exit /b
call npm run build
call npm run build:web
pause
