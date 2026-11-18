@echo off
setlocal EnableExtensions

rem ============================================================================
rem INVEST IQ - Update Public Origin for Email Verification and Password Reset
rem Usage:
rem   scripts\set-public-origin.cmd https://your-tunnel.trycloudflare.com
rem   scripts\set-public-origin.cmd --local
rem ============================================================================

if "%~1"=="" (
    echo Usage:
    echo   scripts\set-public-origin.cmd https://your-tunnel.trycloudflare.com
    echo   scripts\set-public-origin.cmd --local
    exit /b 1
)

set "TARGET=%~1"
set "REPO_ROOT=%~dp0.."
set "ENV_FILE=%REPO_ROOT%\apps\core-api\.env"

if not exist "%ENV_FILE%" (
    echo ERROR: Could not find "%ENV_FILE%"
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command "$target = '%TARGET%'.Trim().TrimEnd('/'); $envPath = '%ENV_FILE%'; if ($target -ieq '--local') { $newPub = ''; Write-Host 'Reverting email links to local development origin (FRONTEND_URL=http://localhost:3000)...' } else { if ($target -notmatch '^https://[A-Za-z0-9.-]+(:[0-9]+)?$') { Write-Error 'Public origin must be a valid https:// origin with no path or query (e.g. https://example.trycloudflare.com)'; exit 1 }; $newPub = $target; Write-Host ('Setting PUBLIC_FRONTEND_URL=' + $newPub) }; $lines = Get-Content -LiteralPath $envPath; $hasFront = $false; $hasPub = $false; $out = @(); foreach ($line in $lines) { if ($line -match '^\s*FRONTEND_URL=') { $hasFront = $true; $out += $line } elseif ($line -match '^\s*PUBLIC_FRONTEND_URL=') { $hasPub = $true; $out += ('PUBLIC_FRONTEND_URL=' + $newPub) } else { $out += $line } }; if (-not $hasFront) { $out += 'FRONTEND_URL=http://localhost:3000' }; if (-not $hasPub) { $out += ('PUBLIC_FRONTEND_URL=' + $newPub) }; Set-Content -LiteralPath $envPath -Value $out -Encoding UTF8"

if errorlevel 1 (
    exit /b 1
)

echo Recreating ONLY core-api container (preserving all volumes and other services)...
pushd "%REPO_ROOT%"
docker compose up -d --no-deps --force-recreate core-api
if errorlevel 1 (
    popd
    echo ERROR: Failed to recreate core-api container.
    exit /b 1
)

echo Waiting for investiq-core-api startup...
timeout /t 5 /nobreak >nul
docker exec investiq-core-api python -c "from src.config import get_settings; s = get_settings(); print('ACTIVE email_base_url =', s.email_base_url)"
popd

echo Done.
endlocal