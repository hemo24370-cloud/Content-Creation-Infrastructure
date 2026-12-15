@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py "01_product_video.py"
) else (
  python "01_product_video.py"
)
echo.
pause
