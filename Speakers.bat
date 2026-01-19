@echo off
REM Teams Meeting Recorder - With Speaker Identification
REM Double-click this file to record with speaker diarization

echo.
echo ========================================
echo  Teams Meeting Recorder
echo  WITH SPEAKER IDENTIFICATION
echo ========================================
echo.
echo This will identify who said what:
echo   [SPEAKER_00], [SPEAKER_01], etc.
echo.
echo Video will be converted to audio for faster processing
echo (both video and audio files will be kept as backup)
echo.
echo FIRST TIME? You need to accept THREE model licenses:
echo   1. https://huggingface.co/pyannote/speaker-diarization-3.1
echo   2. https://huggingface.co/pyannote/speaker-diarization-community-1
echo   3. https://huggingface.co/pyannote/segmentation-3.0
echo   Click "Agree and access repository" on each page
echo   (See SPEAKER_DIARIZATION.md or README.md for help)
echo.
echo Starting recording...
echo Press Ctrl+C to stop recording
echo.

REM Activate virtual environment and start recording with diarization
call .venv\Scripts\activate.bat
python -m transcriber record --diarize

echo.
echo Recording stopped and transcribed with speakers!
pause
