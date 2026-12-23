@echo off
cd /d "%~dp0"
.venv\Scripts\python -c "import socket;socket.create_connection(('127.0.0.1',5672),1)" 2>nul
if errorlevel 1 start "HopLib Broker" cmd /k Broker.cmd
.venv\Scripts\python -c "import time,socket,sys;sys.exit(0 if any((time.sleep(1) or socket.socket().connect_ex(('127.0.0.1',5672))==0) for i in range(60)) else 1)"
if errorlevel 1 (
 echo RabbitMQ is not ready. Check the broker terminal.
 pause
 exit /b 1
)
for %%r in (web validate notify) do start "HopLib %%r" cmd /k .venv\Scripts\python Source_Code\app.py %%r
timeout /t 3 >nul
start "" http://127.0.0.1:8000
