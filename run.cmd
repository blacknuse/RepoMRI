@echo off
setlocal
where py >nul 2>nul
if %errorlevel%==0 (
  py "%~dp0run.py" %*
) else (
  python "%~dp0run.py" %*
)
set "rc=%errorlevel%"
endlocal & exit /b %rc%
