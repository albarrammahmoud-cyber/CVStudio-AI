@echo off
title HirePath AI - Cloudflare Backup Tunnel
color 0B
echo ====================================================================
echo   HirePath AI(TM) - Free Cloudflare Backup Domain (No Card Needed)
echo ====================================================================
echo.
echo [Info] Make sure DATABASE_URL in your .env points to your shared
echo        Supabase PostgreSQL Session Pooler URI to stay synced.
echo.

cd /d "%~dp0"

set "CF_EXE="
where cloudflared >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    set "CF_EXE=cloudflared"
) else if exist "%~dp0cloudflared.exe" (
    set "CF_EXE=%~dp0cloudflared.exe"
)

if "%CF_EXE%"=="" (
    echo [1/3] Downloading official cloudflared for Windows...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "try { Invoke-WebRequest -Uri 'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe' -OutFile '%~dp0cloudflared.exe' -UseBasicParsing; exit 0 } catch { Write-Host $_.Exception.Message -ForegroundColor Red; exit 1 }"
    if not exist "%~dp0cloudflared.exe" (
        echo.
        echo [ERROR] Could not download cloudflared.exe automatically.
        echo         Please check your internet connection and try again.
        pause
        exit /b 1
    )
    set "CF_EXE=%~dp0cloudflared.exe"
    echo [OK] cloudflared.exe downloaded successfully!
    echo.
) else (
    echo [1/3] Found cloudflared: %CF_EXE%
    echo.
)

netstat -ano | findstr ":8000 " | findstr "LISTENING" >nul
if %ERRORLEVEL% NEQ 0 (
    echo [2/3] Starting HirePath AI server on http://127.0.0.1:8000 ...
    start "HirePath AI - Backend Server" cmd /k "cd /d \"%~dp0\" && python -m uvicorn server:app --host 127.0.0.1 --port 8000"
    echo       Waiting 4 seconds for server to boot...
    timeout /t 4 /nobreak >nul
) else (
    echo [2/3] Server is already running on port 8000. Reusing it!
)

echo.
echo [3/3] Opening FREE Cloudflare HTTPS Tunnel...
echo ====================================================================
echo   Copy the URL ending with  .trycloudflare.com  shown below!
echo   Keep BOTH windows open while using this backup domain.
echo ====================================================================
echo.

"%CF_EXE%" tunnel --url http://127.0.0.1:8000

echo.
echo [Info] Tunnel closed.
pause
