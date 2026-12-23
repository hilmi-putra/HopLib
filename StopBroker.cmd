@echo off
setlocal
cd /d "%~dp0"
set "ERLANG_HOME=%CD%\otp"
set "RABBITMQ_BASE=%CD%\local"
set "HOMEDRIVE=%CD:~0,2%"
set "HOMEPATH=%CD:~2%\local"
set "ERL_EPMD_ADDRESS=127.0.0.1"
set "RABBITMQ_NODENAME=hop@localhost"
set "RABBITMQ_ALLOW_INPUT="
call rabbitmq_server-4.1.4\sbin\rabbitmqctl.bat -n hop@localhost stop
