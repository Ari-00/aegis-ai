@echo off
cd /d "%~dp0"
py -3.12 scripts\windows.py normal
if errorlevel 1 pause
