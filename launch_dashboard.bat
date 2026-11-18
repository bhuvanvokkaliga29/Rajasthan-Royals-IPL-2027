@echo off
title Rajasthan Royals SupeRR Selector Dashboard
echo ======================================================================
echo    RAJASTHAN ROYALS SUPERR SELECTOR SEASON 2 - DASHBOARD LAUNCHER
echo ======================================================================
echo.
echo Launching local analytics web server...
echo.
cd /d "%~dp0dashboard"
python serve.py
if %ERRORLEVEL% NEQ 0 (
    echo Python server launch encountered an issue.
    echo Opening dashboard directly via default browser...
    start "" "%~dp0dashboard\index.html"
)
pause
