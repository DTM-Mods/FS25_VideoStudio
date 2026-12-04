@echo off
rem Runs fs25_video.py with py, or python if there is no py; --test: every offline test (tests/run_all.py).
set "VS_DIR=%~dp0"
where py >nul 2>&1 && set "VS_PY=py -3" || set "VS_PY=python"
if "%~1"=="--test" goto test
%VS_PY% "%VS_DIR%fs25_video.py" %*
exit /b
:test
%VS_PY% "%VS_DIR%..\tests\run_all.py"
exit /b %ERRORLEVEL%
