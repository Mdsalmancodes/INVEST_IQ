@echo off
setlocal

echo ========================================================================
echo   INVEST IQ TERMINAL V2.7.0 - SAFE PUBLIC DEPLOYMENT SHUTDOWN
echo ========================================================================
cd /d C:\md_salman\INVEST_IQ

echo [1/3] Stopping any active cloudflared tunnel process...
taskkill /F /IM cloudflared.exe >nul 2>&1

echo [2/3] Stopping single-origin reverse proxy gateway...
docker compose -f docker-compose.yml -f docker-compose.public-demo.yml stop gateway
docker compose -f docker-compose.yml -f docker-compose.public-demo.yml rm -f gateway

echo [3/3] Note: PostgreSQL, Redis, AI-Service, and Core-API remain safely preserved locally.
echo To also stop Docker backend containers ^(without deleting volumes^):
echo     docker compose stop
echo.
echo Shutdown of public exposure complete.
endlocal

