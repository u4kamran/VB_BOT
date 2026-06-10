@echo off

echo Starting Ngrok...

start "" E:\automationagent\ngrok http http://192.168.92.108:5000

timeout /t 5 >nul

echo Starting Python...

echo Starting SQL Server Connection Bridge...

start "" python E:\automationagent\sql_bridge.py

timeout /t 5 >nul

echo Starting BOT...

start "" python E:\automationagent\ERP_BOT.py

echo System Started

pause