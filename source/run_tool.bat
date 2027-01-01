@echo off
setlocal
cd /d "%~dp0"
if not defined LOGO_PYTHON set "LOGO_PYTHON=python"
"%LOGO_PYTHON%" -c "import PIL, tkinter" >nul 2>&1
if errorlevel 1 (
  echo Python with Pillow and Tk not found. Set LOGO_PYTHON or install dependencies.
  echo Run the selected Python with: -m pip install -r requirements.txt
  exit /b 1
)
"%LOGO_PYTHON%" logo_batch_tool.py
exit /b %errorlevel%