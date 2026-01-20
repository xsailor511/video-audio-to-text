@echo off
setlocal enabledelayedexpansion

if "%~1"=="" (
    echo Error: Please provide a directory path
    echo Usage: %~nx0 "D:\path\to\mp4_files"
    exit /b 1
)

set "source_dir=%~1"
set "wav_dir=%source_dir%\wav"

if not exist "%source_dir%" (
    echo Error: Directory does not exist: %source_dir%
    exit /b 1
)

if not exist "%wav_dir%" (
    mkdir "%wav_dir%"
    echo Created directory: %wav_dir%
)

echo Processing MP4 files in: %source_dir%
echo Output directory: %wav_dir%
echo.

set count=0

for %%f in ("%source_dir%\*.mp4") do (
    set "input_file=%%f"
    set "filename=%%~nf"
    set "output_file=%wav_dir%\!filename!.wav"
    
    echo Converting: %%~nxf
    ffmpeg -i "!input_file!" -vn -acodec pcm_s16le -ar 44100 -ac 2 "!output_file!" -y -loglevel error
    
    if exist "!output_file!" (
        echo Success: !filename!.wav
        set /a count+=1
    ) else (
        echo Failed: !filename!.wav
    )
    echo.
)

echo Conversion completed.
echo Total files processed: %count%
pause
