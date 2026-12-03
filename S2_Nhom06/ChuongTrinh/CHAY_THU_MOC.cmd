@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
title Moc - chay thu tai may
if exist "%~dp0SourceCode\.venv\Scripts\python.exe" (
    "%~dp0SourceCode\.venv\Scripts\python.exe" "%~dp0mo_moc.py"
) else (
    where py.exe >nul 2>nul
    if errorlevel 1 (
        python "%~dp0mo_moc.py"
    ) else (
        py -3 "%~dp0mo_moc.py"
    )
)
if errorlevel 1 pause
