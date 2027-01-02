@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
call setup\start.cmd install
set "RC=%ERRORLEVEL%"
popd
if not "%RC%"=="0" pause
if "%RC%"=="0" pause
exit /b %RC%
