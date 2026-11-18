@echo off
setlocal enabledelayedexpansion

echo ========================================================================
echo   INVEST IQ TERMINAL V2.7.0 - LOCAL PRODUCTION ^& GATEWAY STARTUP
echo ========================================================================
cd /d C:\md_salman\INVEST_IQ

echo [1/4] Verifying Docker backend services (PostgreSQL, Redis, AI-Service, Core-API)...
docker compose up -d postgres redis ai-service core-api
if errorlevel 1 (
    echo ERROR: Failed to start Docker backend services. Ensure Docker Desktop is running.
    exit /b 1
)

echo [2/4] Starting single-origin reverse proxy gateway on http://127.0.0.1:8888 ...
docker compose -f docker-compose.yml -f docker-compose.public-demo.yml up -d gateway
if errorlevel 1 (
    echo ERROR: Failed to start investiq-gateway Nginx container.
    exit /b 1
)

echo [3/4] Checking production Next.js build (.next)...
if not exist "apps\web\.next\BUILD_ID" (
    echo Building production Next.js bundle...
    call pnpm --filter @investiq/web run build
    if errorlevel 1 (
        echo ERROR: Production Next.js build failed.
        exit /b 1
    )
)

echo [4/4] Launching Next.js production server (next start on port 3000)...
start "INVEST IQ Web Production (3000)" cmd /k "cd /d C:\md_salman\INVEST_IQ && set NODE_ENV=production && pnpm --filter @investiq/web run start"

echo.
echo ========================================================================
echo   LOCAL PRODUCTION STACK STARTED
echo   - Direct Frontend:       http://localhost:3000
echo   - Single-Origin Gateway: http://127.0.0.1:8888
echo   - Private Backend Only:  PostgreSQL, Redis, AI-Service (never exposed)
echo.
echo   Next step for temporary free HTTPS demo:
echo     scripts\start_cloudflare_tunnel.cmd
echo ========================================================================
endlocal
