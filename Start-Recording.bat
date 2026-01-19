@echo off
REM Teams Meeting Recorder - Simple Launcher
REM Double-click this file to start recording

echo.
echo ========================================
echo  Teams Meeting Recorder
echo ========================================
echo.
echo Starting recording (auto-detecting audio device)...
echo Video will be converted to audio for faster transcription
echo (both video and audio files will be kept as backup)
echo.
echo Press Ctrl+C to stop recording
echo.

REM Activate virtual environment and start recording
call .venv\Scripts\activate.bat
python -m transcriber record

echo.
echo Recording stopped.
pause
