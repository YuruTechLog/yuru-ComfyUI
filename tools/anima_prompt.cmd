@echo off
setlocal
chcp 65001 >nul
"C:\AI\ComfyUI_windows_portable\python_embeded\python.exe" -B -X utf8 "%~dp0anima_prompt_menu.py"
if errorlevel 1 pause
