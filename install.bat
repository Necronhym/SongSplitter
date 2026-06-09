@echo off
echo ==========================
echo  Demucs Stem Tool Setup
echo ==========================

:: Upgrade pip
python -m pip install --upgrade pip

echo.
echo Installing Python packages...
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu

pip install demucs pydub tkinter

echo.
echo Checking FFmpeg...

ffmpeg -version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo FFmpeg not found.
    echo Please install FFmpeg and add it to PATH:
    echo https://www.gyan.dev/ffmpeg/builds/
    pause
    exit /b
)

echo.
echo Pre-downloading Demucs model (first run warmup)...
python -c "from demucs.pretrained import get_model; get_model('htdemucs')"

echo.
echo ==========================
echo  INSTALL COMPLETE
echo ==========================
pause