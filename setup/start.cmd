@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0.." || exit /b 1
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONNOUSERSITE=1"
set "PYTHONUTF8=1"
set "VIRTUAL_ENV="
set "PIP_CONFIG_FILE=NUL"
set "PIP_TARGET="
set "PIP_PREFIX="
set "PIP_USER="
set "DBPY="
if exist ".duckbook\python.txt" set /p "DBPY="<".duckbook\python.txt"
if defined DBPY if exist "%DBPY%" goto ready
if /i not "%~1"=="install" goto missing
echo [1/4] Windows x64 - Python 3.12 / Conda 확인
if /i not "%PROCESSOR_ARCHITECTURE%"=="AMD64" goto arch
if not exist ".duckbook" mkdir ".duckbook"
if not exist "ch03\requirements-recording.txt" goto missing
if /i "%~2"=="portable" goto download
if /i "%~2"=="local" goto local
if defined CONDA_EXE if exist "%CONDA_EXE%" goto conda
for %%D in ("%USERPROFILE%\anaconda3" "%USERPROFILE%\miniconda3" "%ProgramData%\anaconda3" "%ProgramData%\miniconda3" "%LOCALAPPDATA%\anaconda3" "%LOCALAPPDATA%\miniconda3") do if exist "%%~D\Scripts\conda.exe" set "CONDA_EXE=%%~D\Scripts\conda.exe"
if not defined CONDA_EXE for /f "delims=" %%D in ('where conda.exe 2^>nul') do if not defined CONDA_EXE set "CONDA_EXE=%%D"
if defined CONDA_EXE goto conda
goto local
:conda
for %%D in ("%CONDA_EXE%") do set "DBBASE=%%~dpD..\python.exe"
if not exist "%DBBASE%" goto local
"%DBBASE%" -I -X utf8 setup\install.py conda "%CONDA_EXE%"
if errorlevel 1 goto local
goto installed
:local
set "DBPY="
if exist ".venv\Scripts\python.exe" set "DBPY=%CD%\.venv\Scripts\python.exe"
if defined DBPY goto localtest
for /f "delims=" %%P in ('where python.exe 2^>nul ^| findstr /i /v WindowsApps') do if not defined DBPY set "DBPY=%%P"
if not defined DBPY goto pylauncher
:localtest
"%DBPY%" -I -c "import sys;sys.exit(0 if sys.version_info[:2]==(3,12) and sys.maxsize>2**32 else 1)" >nul 2>&1
if errorlevel 1 goto pylauncher
"%DBPY%" -I -X utf8 setup\install.py install
if errorlevel 1 goto failed
goto installed
:pylauncher
where py.exe >nul 2>&1 || goto download
py -3.12 -I -c "import sys;sys.exit(0 if sys.maxsize>2**32 else 1)" >nul 2>&1
if errorlevel 1 goto download
py -3.12 -I -X utf8 setup\install.py install
if errorlevel 1 goto failed
goto installed
:download
echo Python 3.12 준비 중 - PyPI에서 uv를 받아 SHA-256을 확인합니다.
set "UV_PYTHON_INSTALL_DIR=%CD%\.duckbook\python"
set "UV_CACHE_DIR=%CD%\.duckbook\cache"
set "UV_LINK_MODE=copy"
set "UV_PYTHON_PREFERENCE=only-managed"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; $p=Join-Path (Get-Location) '.duckbook\uv.whl'; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -UseBasicParsing -Uri 'https://files.pythonhosted.org/packages/c6/3b/0c1e2fe29bb0d87f6ba80b278c70f1d6b773646b548c56e8c99c5e48ac4c/uv-0.13.15-py3-none-win_amd64.whl' -OutFile $p; if([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes($p))).Replace('-','') -ne '6183584b554ee33119f58fde4fb7b30bbabc31515a8b4f6bcc7933dc9810c97b'){throw 'SHA256 mismatch'}; Add-Type -AssemblyName System.IO.Compression.FileSystem; $z=[IO.Compression.ZipFile]::OpenRead($p); try{[IO.Compression.ZipFileExtensions]::ExtractToFile($z.GetEntry('uv-0.13.15.data/scripts/uv.exe'),(Join-Path (Get-Location) '.duckbook\uv.exe'),$true)}finally{$z.Dispose()}"
if errorlevel 1 goto failed
".duckbook\uv.exe" run --no-config --no-project --isolated --python 3.12 python -I -X utf8 setup\install.py install
if errorlevel 1 goto failed
:installed
set /p "DBPY="<".duckbook\python.txt"
:ready
if not exist "%DBPY%" goto missing
"%DBPY%" -I -X utf8 setup\install.py "%~1" "%~2" "%~3"
set "RC=%ERRORLEVEL%"
goto end
:arch
echo Windows 11 x64 전용입니다.
goto failed
:missing
echo ZIP 전체를 압축 해제하고 01 설치부터 실행하세요.
:failed
echo 설치를 마치지 못했습니다. 위 오류와 logs 폴더를 확인하세요.
set "RC=1"
:end
popd
exit /b %RC%
