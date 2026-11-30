@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv
    if errorlevel 1 goto :error
)

.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto :error

rem Chi cai wheel da bien dich san; khong can Visual Studio/C++ compiler.
.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
if errorlevel 1 goto :error

.venv\Scripts\python.exe svm_student_performance.py
if errorlevel 1 goto :error

echo.
echo HOAN THANH. Xem ket qua trong thu muc outputs.
pause
exit /b 0

:error
echo.
echo CHAY THAT BAI. Kiem tra Python, Internet va thong bao loi o tren.
pause
exit /b 1
