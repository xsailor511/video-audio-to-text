@echo off
setlocal enabledelayedexpansion

if "%~1"=="" (
    echo Error: Please provide a directory path
    echo Usage: %~nx0 "D:\path\to\video_files"
    exit /b 1
)

set "video_dir=%~1"

if not exist "%video_dir%" (
    echo Error: Directory does not exist: %video_dir%
    exit /b 1
)

echo ========================================
echo Video to Text Processing Pipeline
echo ========================================
echo Video directory: %video_dir%
echo.

REM Step 1: Convert MP4 to WAV
echo [Step 1/4] Converting MP4 files to WAV format...
call ffmpeg_mp4_to_wav_all_dir.bat "%video_dir%"
if errorlevel 1 (
    echo Error: MP4 to WAV conversion failed
    exit /b 1
)
echo MP4 to WAV conversion completed
echo.

REM Step 2: Convert WAV to JSON
set "wav_dir=%video_dir%\wav"
echo [Step 2/4] Converting WAV files to JSON using ASR...
if not exist "%wav_dir%" (
    echo Error: WAV directory not found: %wav_dir%
    exit /b 1
)
python wav_to_json.py --wav_dir "%wav_dir%"
if errorlevel 1 (
    echo Error: WAV to JSON conversion failed
    exit /b 1
)
echo WAV to JSON conversion completed
echo.

REM Step 3: Convert JSON to TXT
set "json_dir=%video_dir%\wav\json"
echo [Step 3/4] Converting JSON files to TXT format...
if not exist "%json_dir%" (
    echo Error: JSON directory not found: %json_dir%
    exit /b 1
)
python json_to_text.py --json_dir "%json_dir%"
if errorlevel 1 (
    echo Error: JSON to TXT conversion failed
    exit /b 1
)
echo JSON to TXT conversion completed
echo.

REM Step 4: Summary
echo [Step 4/4] Processing completed
echo ========================================
echo Summary:
echo - MP4 files: %video_dir%
echo - WAV files: %wav_dir%
echo - JSON files: %json_dir%
echo - TXT files: %json_dir%\text
echo ========================================
echo All processing completed successfully!
pause
