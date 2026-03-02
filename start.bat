@echo off
REM Platinum Tier - Start All Services (Windows)
REM Usage: start.bat

echo ==============================================
echo PLATINUM TIER - STARTING ALL SERVICES
echo ==============================================

REM Check if .env.local exists
if not exist .env.local (
    echo Creating .env.local from template...
    copy .env.example .env.local
    echo Please edit .env.local with your configuration
)

REM Create required directories
if not exist logs mkdir logs
if not exist vault\Cloud_Drafts mkdir vault\Cloud_Drafts
if not exist vault\Signals mkdir vault\Signals
if not exist vault\Updates mkdir vault\Updates
if not exist vault\In_Progress\local mkdir vault\In_Progress\local
if not exist vault\In_Progress\cloud mkdir vault\In_Progress\cloud

REM Start Python services
echo Starting Cloud Agent...
start "Cloud Agent" py agents\cloud\agent.py

echo Starting Local Agent...
start "Local Agent" py agents\local\agent.py

echo Starting Cloud Sync Watcher...
start "Cloud Sync" py scripts\cloud_sync_watcher.py

echo Starting Health Monitor...
start "Health Monitor" py scripts\health_monitor.py

echo Starting Sync MCP Server...
start "Sync MCP" py mcp\sync-mcp\server.py

echo Starting Health MCP Server...
start "Health MCP" py mcp\health-mcp\server.py

echo.
echo ==============================================
echo SERVICES STARTED
echo ==============================================
echo Dashboard: http://localhost:3000
echo.
echo To start the dashboard, run: npm run dev
echo To stop services, close the command windows
echo ==============================================
