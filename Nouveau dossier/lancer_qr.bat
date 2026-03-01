@echo off
REM Lance le script Python generate_qr.py sans afficher le terminal

REM Change le répertoire vers l'emplacement du fichier .bat
cd /d "%~dp0"

REM Lance le script Python sans fenêtre de terminal
start /B pythonw.exe generate_qr_code.py