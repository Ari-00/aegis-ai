@echo off
cd /d "%~dp0"
py -3.12 scripts\windows.py rtx
if errorlevel 1 pause
