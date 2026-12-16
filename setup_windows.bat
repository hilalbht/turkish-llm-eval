@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
echo ============================================
echo  turkish-llm-eval - Windows kurulumu
echo ============================================

echo.
echo [1/5] Python kontrol ediliyor...
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    python --version >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo Python bulunamadi, winget ile kuruluyor...
    winget install -e --id Python.Python.3.12
    set "PY=py -3"
)
%PY% --version

echo.
echo [2/5] Ollama kontrol ediliyor...
set "OLLAMA=ollama"
where ollama >nul 2>nul
if errorlevel 1 (
    if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" (
        set "OLLAMA=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
    ) else (
        echo Ollama bulunamadi, winget ile kuruluyor...
        winget install -e --id Ollama.Ollama
        set "OLLAMA=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
    )
)
"%OLLAMA%" --version

echo.
echo [3/5] Model indiriliyor (qwen2.5:7b, ~4.7 GB, biraz surebilir)...
"%OLLAMA%" pull qwen2.5:7b
if errorlevel 1 (
    echo Ollama servisi baslatiliyor ve tekrar deneniyor...
    start "" /b "%OLLAMA%" serve
    timeout /t 5 >nul
    "%OLLAMA%" pull qwen2.5:7b
)

echo.
echo [4/5] Sanal ortam ve paketler kuruluyor...
if not exist .venv %PY% -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip -q
pip install -r requirements.txt -q

echo.
echo [5/5] Testler calistiriliyor...
pytest -v

echo.
echo ============================================
echo  Gercek modelle deneme (ilk calistirma 10-60 sn surebilir)
echo ============================================
python smoke_test.py

echo.
echo Kurulum bitti. Bu pencereyi kapatabilirsin.
pause
