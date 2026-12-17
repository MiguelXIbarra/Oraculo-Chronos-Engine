@echo off
TITLE Oraculo Chronos Engine - Unified Dev Launcher
COLOR 06

echo ============================================================================
echo   SOFTWARE TECHNOLOGIES - ORACULO CHRONOS ENGINE (ST IA)
echo   Legacy Modernization, Safe AST Transmutation & Zero-Regression Engine
echo ============================================================================
echo.

cd /d "%~dp0"

echo [*] Liberando puertos 8006 y 3001 si estaban ocupados...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8006 ^| findstr LISTENING') do (
    echo [*] Matando proceso %%a en puerto 8006...
    taskkill /F /PID %%a >nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3001 ^| findstr LISTENING') do (
    echo [*] Matando proceso %%a en puerto 3001...
    taskkill /F /PID %%a >nul 2>&1
)

echo [1/2] Iniciando Motor Backend (FastAPI en http://localhost:8006)...
start "Oraculo Backend API" cmd /k "cd backend && python -m uvicorn app.main:app --reload --port 8006"

echo [2/2] Iniciando Interfaz Web (Next.js en http://localhost:3001)...
start "Oraculo Web Cockpit" cmd /k "cd frontend && npm run dev"

echo.
echo ============================================================================
echo   Oraculo Chronos Engine se esta ejecutando:
echo   - Web Cockpit:  http://localhost:3001
echo   - Backend API:  http://localhost:8006
echo   - Swagger Docs: http://localhost:8006/docs
echo ============================================================================
pause
