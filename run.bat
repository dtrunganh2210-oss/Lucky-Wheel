@echo off
chcp 65001 >nul
title Vong Quay May Man - Python Flask & SQLite
cd /d "%~dp0"

echo ====================================================
echo    KHOI DONG DU AN: VONG QUAY MAY MAN (FLASK)
echo ====================================================
echo.

:: 1. Kiem tra Python tren may
set PYTHON_CMD=python
python --version >nul 2>&1
if errorlevel 1 (
    py --version >nul 2>&1
    if errorlevel 1 (
        echo [LOI] Khong tim thay Python! Hay cai dat Python truoc khi chay.
        pause
        exit /b 1
    )
    set PYTHON_CMD=py
)

:: 2. Tu dong cai dat thu vien
echo [1/3] Dang kiem tra va cai dat thu vien Flask...
if exist "requirements.txt" (
    %PYTHON_CMD% -m pip install -r requirements.txt
) else (
    %PYTHON_CMD% -m pip install flask
)
if errorlevel 1 (
    echo [LOI] Cai dat thu vien that bai! Hay kiem tra ket noi mang.
    pause
    exit /b 1
)

:: 3. Tu dong mo trinh duyet sau 2 giay va chay server
echo.
echo [2/3] Dang mo trinh duyet tai http://127.0.0.1:5000 ...
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://127.0.0.1:5000"

echo [3/3] Dang khoi chay may chu Flask (Nhan Ctrl + C de dung)...
echo.
%PYTHON_CMD% "du-an-ca-nhan.py"

pause