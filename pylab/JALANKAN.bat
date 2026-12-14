@echo off
title PyLab - Server Compiler Python ^& Ujian
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Python belum terpasang atau belum masuk PATH.
  echo Pasang Python dari https://www.python.org lalu jalankan file ini lagi.
  pause
  exit /b 1
)
python server.py %*
echo.
echo Server berhenti. Tekan tombol apa saja untuk menutup jendela ini.
pause >nul
