#!/bin/bash
# Platinum Tier - Start All Services
# Usage: ./start.sh

set -e

echo "=============================================="
echo "PLATINUM TIER - STARTING ALL SERVICES"
echo "=============================================="

# Check if .env.local exists
if [ ! -f .env.local ]; then
    echo "Creating .env.local from template..."
    cp .env.example .env.local
    echo "Please edit .env.local with your configuration"
fi

# Create required directories
mkdir -p logs vault/Cloud_Drafts vault/Signals vault/Updates vault/In_Progress/local vault/In_Progress/cloud

# Start Python services in background
echo "Starting Cloud Agent..."
python3 agents/cloud/agent.py &
CLOUD_PID=$!

echo "Starting Local Agent..."
python3 agents/local/agent.py &
LOCAL_PID=$!

echo "Starting Cloud Sync Watcher..."
python3 scripts/cloud_sync_watcher.py &
SYNC_PID=$!

echo "Starting Health Monitor..."
python3 scripts/health_monitor.py &
HEALTH_PID=$!

echo "Starting Sync MCP Server..."
python3 mcp/sync-mcp/server.py &
SYNC_MCP_PID=$!

echo "Starting Health MCP Server..."
python3 mcp/health-mcp/server.py &
HEALTH_MCP_PID=$!

# Wait a moment for services to start
sleep 2

echo ""
echo "=============================================="
echo "SERVICES STARTED"
echo "=============================================="
echo "Cloud Agent PID: $CLOUD_PID"
echo "Local Agent PID: $LOCAL_PID"
echo "Cloud Sync PID: $SYNC_PID"
echo "Health Monitor PID: $HEALTH_PID"
echo "Sync MCP PID: $SYNC_MCP_PID"
echo "Health MCP PID: $HEALTH_MCP_PID"
echo ""
echo "Dashboard: http://localhost:3000"
echo ""
echo "To start the dashboard, run: npm run dev"
echo "To stop all services, press Ctrl+C or run: kill $CLOUD_PID $LOCAL_PID $SYNC_PID $HEALTH_PID $SYNC_MCP_PID $HEALTH_MCP_PID"
echo "=============================================="

# Wait for all background processes
wait
