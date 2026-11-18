@echo off
setlocal

echo ========================================================================
echo   INVEST IQ TERMINAL V2.7.0 - FREE CLOUDFLARE QUICK TUNNEL (HTTPS)
echo ========================================================================
echo.

where cloudflared >nul 2>&1
if errorlevel 1 (
    echo [MISSING] cloudflared is not installed or not in PATH.
    echo.
    echo Install safely via Windows Package Manager ^(free, no account needed^):
    echo     winget install --id Cloudflare.cloudflared
    echo.
    echo After installation, close and reopen CMD, then run this script again.
    exit /b 1
)

echo Verifying single-origin gateway at http://127.0.0.1:8888/gateway-health ...
curl -fsS http://127.0.0.1:8888/gateway-health >nul 2>&1
if errorlevel 1 (
    echo ERROR: Single-origin gateway is not responding on http://127.0.0.1:8888.
    echo Run scripts\start_public_demo.cmd first!
    exit /b 1
)

echo.
echo Starting temporary HTTPS Quick Tunnel pointing ONLY to http://127.0.0.1:8888 ...
echo IMPORTANT:
echo   - Keep this laptop powered on while demonstrating.
echo   - Copy the generated https://*.trycloudflare.com URL from the output below.
echo   - Press Ctrl+C when finished, then run scripts\stop_public_demo.cmd.
echo.
cloudflared tunnel --url http://127.0.0.1:8888
endlocal
