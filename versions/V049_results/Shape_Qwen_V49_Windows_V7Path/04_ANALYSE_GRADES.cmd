@echo off
setlocal
cd /d "%~dp0"
if not defined QWEN_PYTHON set "QWEN_PYTHON=python"
if not defined QWEN_GPU set "QWEN_GPU=-1"
"%QWEN_PYTHON%" qwen49.py analyse --gpu %QWEN_GPU%
set "rc=%errorlevel%"
pause
exit /b %rc%
