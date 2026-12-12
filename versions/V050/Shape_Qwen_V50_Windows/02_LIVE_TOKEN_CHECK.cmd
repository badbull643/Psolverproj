@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
if not defined QWEN_PYTHON set "QWEN_PYTHON=D:\ShapeOfProblem\venv\Scripts\python.exe"
if exist "%QWEN_PYTHON%" goto found
if exist "%~dp0..\.venv\Scripts\python.exe" set "QWEN_PYTHON=%~dp0..\.venv\Scripts\python.exe"
if exist "%QWEN_PYTHON%" goto found
echo Original V7 Python not found at D:\ShapeOfProblem\venv\Scripts\python.exe
echo Choose your original environment's Scripts\python.exe, or press Enter to cancel.
set "QWEN_PYTHON="
set /p "QWEN_PYTHON=Full path to python.exe: "
if not defined QWEN_PYTHON goto failed
set "QWEN_PYTHON=%QWEN_PYTHON:"=%"
if not exist "%QWEN_PYTHON%" goto failed
:found
if not defined QWEN_GPU set "QWEN_GPU=-1"
echo Checking the V7 Python environment before loading the model ...
"%QWEN_PYTHON%" -c "import sys; print(sys.executable, flush=True); import llama_cpp; print('llama_cpp', llama_cpp.__version__); sys.exit(0 if llama_cpp.__version__=='0.3.4' else 1)"
if errorlevel 1 goto failed
"%QWEN_PYTHON%" qwen50.py check --gpu %QWEN_GPU%
if errorlevel 1 goto failed
echo Step complete.
pause
exit /b 0
:failed
echo Stopped. Please keep the message above for troubleshooting.
pause
exit /b 1
