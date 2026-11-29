@echo off
setlocal
chcp 65001 >nul
set "entry=anima_prompt_web.py"
if /i "%~1"=="--menu" set "entry=anima_prompt_menu.py"
"C:\AI\ComfyUI_windows_portable\python_embeded\python.exe" -B -X utf8 "%~dp0%entry%"
if errorlevel 1 pause
