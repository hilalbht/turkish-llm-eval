@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo ============================================
echo  turkish-llm-eval - gercek modelle degerlendirme
echo ============================================
echo 25 metin modele ozetletilecek, birkac dakika surebilir.
echo.

call .venv\Scripts\activate.bat
pip install -r requirements-dev.txt -q

set "OLLAMA=ollama"
where ollama >nul 2>nul || set "OLLAMA=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
"%OLLAMA%" list >nul 2>nul || (
    echo Ollama baslatiliyor...
    start "" /b "%OLLAMA%" serve
    timeout /t 5 >nul
)

python -m evals.run_eval

echo.
echo Sonuclar results klasorune kaydedildi (latest.md ve .json dosyasi).
pause
