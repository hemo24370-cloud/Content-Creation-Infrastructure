@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py "03_article_to_audio.py"
) else (
  python "03_article_to_audio.py"
)
echo.
pause
