@echo off
REM Swimming Results Processor - Batch File
REM Drag and drop .res files onto this file to process them

echo ========================================
echo Swimming Results Processor
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from python.org
    echo.
    pause
    exit /b 1
)

REM Check if a file was dropped onto the batch file
if "%~1"=="" (
    echo No file specified!
    echo.
    echo HOW TO USE:
    echo 1. Drag and drop a .res file onto this batch file
    echo    OR
    echo 2. Run from command line: Process_Swimming_Results.bat yourfile.res
    echo.
    pause
    exit /b 1
)

REM Process the file
echo Processing: %~nx1
echo.
python "%~dp0swim_results.py" "%~1"

echo.
if errorlevel 1 (
    echo ERROR: Processing failed!
) else (
    echo SUCCESS! HTML file created.
    echo Opening the HTML file...
    echo.
    
    REM Open the HTML file in default browser
    start "" "%~dpn1.html"
)

echo.
pause
