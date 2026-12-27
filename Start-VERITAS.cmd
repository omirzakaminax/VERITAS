@echo off
setlocal
pushd "%~dp0" || goto failed
python start_veritas.py
if errorlevel 1 goto failed
popd
exit /b 0
:failed
echo.
echo VERITAS could not start. Please copy the error above for troubleshooting.
pause
exit /b 1
