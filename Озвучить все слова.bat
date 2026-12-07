@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Озвучка слов — Spanish Narrator

echo.
echo  Озвучка всех слов уроков голосом Spanish Narrator (VoiceStudio).
echo  Перед запуском откройте программу VoiceStudio и не закрывайте её до конца.
echo  Можно прервать (закрыть окно) и запустить снова: готовые слова пропускаются.
echo.

curl -s -o nul -w "%%{http_code}" http://127.0.0.1:3900/openapi.json | findstr 200 >nul
if errorlevel 1 (
  echo  [!] VoiceStudio не отвечает. Запустите программу и откройте этот файл снова.
  pause
  exit /b 1
)

rem --all: переозвучить и уроки 1-4 тем же голосом, чтобы всё звучало одинаково.
python tools\voice_words.py --all
if errorlevel 1 (
  echo.
  echo  [!] Озвучка остановилась с ошибкой — см. сообщение выше. Запустите файл снова, продолжит с места остановки.
  pause
  exit /b 1
)

echo.
echo  Сборка приложения с новыми звуками...
call npm run build
call npm run build:web

echo.
echo  Готово. Отчёт со словами «послушать вручную»: tools\voice-report.md
pause
