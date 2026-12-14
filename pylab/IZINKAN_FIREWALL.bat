@echo off
rem Membuka port 8000 di Windows Firewall (jaringan Private/Domain) agar laptop siswa bisa mengakses PyLab.
rem Klik kanan file ini -> "Run as administrator". Cukup sekali.
net session >nul 2>nul
if errorlevel 1 (
  echo Jalankan file ini dengan klik kanan -^> Run as administrator.
  pause
  exit /b 1
)
netsh advfirewall firewall delete rule name="PyLab 8000" >nul 2>nul
netsh advfirewall firewall add rule name="PyLab 8000" dir=in action=allow protocol=TCP localport=8000 profile=private,domain
echo.
echo Selesai. Pastikan jaringan Wi-Fi sekolah di Windows diset sebagai "Private network".
pause
