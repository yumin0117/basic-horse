@echo off
cd /d "%~dp0"
set "HORSE_NODE=node"
where node >nul 2>nul
if errorlevel 1 set "HORSE_NODE=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe"
if not exist "node_modules\vite\bin\vite.js" (
  echo Install Node.js 22.12+ and run npm install first.
  pause
  exit /b 1
)
"%HORSE_NODE%" node_modules\vite\bin\vite.js --host 127.0.0.1 --open
pause
