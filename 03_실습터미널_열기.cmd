@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
call setup\start.cmd terminal
set "RC=%ERRORLEVEL%"
popd
if not "%RC%"=="0" pause
exit /b %RC%
