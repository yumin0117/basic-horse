@echo off
cd /d "%~dp0"
where code >nul 2>nul
if not errorlevel 1 (
  code 3DGame.code-workspace
) else (
  start "" "%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe" "%~dp03DGame.code-workspace"
)
