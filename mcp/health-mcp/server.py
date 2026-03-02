#!/usr/bin/env python3
"""
Health MCP Server - Platinum Tier
Provides system health monitoring capabilities via MCP protocol
"""

import os
import sys
import json
import asyncio
import psutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/health-mcp.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('HealthMCP')

# Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
HEALTH_CONFIG_PATH = PROJECT_ROOT / '.health_config.json'
HEALTH_REPORT_PATH = PROJECT_ROOT / 'vault' / 'Updates' / 'health_report.json'

# Thresholds
DEFAULT_THRESHOLDS = {
    'cpu_percent': 90,
    'memory_percent': 85,
    'disk_percent': 90,
}


class HealthMCPServer:
    """MCP Server for system health monitoring"""
    
    def __init__(self):
        self.server_name = 'health-mcp'
        self.version = '1.0.0'
        self.capabilities = {
            'system_health': True,
            'service_status': True,
            'alerts': True,
            'restart_service': True
        }
    
    def get_system_health(self) -> Dict[str, Any]:
        """Get current system health metrics"""
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage(str(PROJECT_ROOT))
        
        return {
            'cpu': {
                'percent': cpu_percent,
                'status': 'critical' if cpu_percent > DEFAULT_THRESHOLDS['cpu_percent'] else 'normal'
            },
            'memory': {
                'percent': memory.percent,
                'available_gb': memory.available / (1024 ** 3),
                'total_gb': memory.total / (1024 ** 3),
                'status': 'critical' if memory.percent > DEFAULT_THRESHOLDS['memory_percent'] else 'normal'
            },
            'disk': {
                'percent': disk.percent,
                'free_gb': disk.free / (1024 ** 3),
                'total_gb': disk.total / (1024 ** 3),
                'status': 'critical' if disk.percent > DEFAULT_THRESHOLDS['disk_percent'] else 'normal'
            },
            'timestamp': datetime.now().isoformat()
        }
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get status of monitored services"""
        services = [
            'cloud-agent',
            'local-agent',
            'cloud-sync',
            'sync-mcp',
            'health-mcp'
        ]
        
        status = {}
        for service in services:
            # Check if process is running
            found = False
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    cmdline = ' '.join(proc.info.get('cmdline', []) or [])
                    if service in cmdline:
                        status[service] = {
                            'status': 'running',
                            'pid': proc.info['pid']
                        }
                        found = True
                        break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if not found:
                status[service] = {
                    'status': 'stopped',
                    'pid': None
                }
        
        return {
            'services': status,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_alerts(self, limit: int = 10) -> Dict[str, Any]:
        """Get recent health alerts"""
        if not HEALTH_CONFIG_PATH.exists():
            return {'alerts': [], 'count': 0}
        
        with open(HEALTH_CONFIG_PATH, 'r') as f:
            config = json.load(f)
        
        alerts = config.get('alerts', [])[-limit:]
        
        return {
            'alerts': alerts,
            'count': len(alerts),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_health_report(self) -> Dict[str, Any]:
        """Get full health report from vault"""
        if not HEALTH_REPORT_PATH.exists():
            return {'error': 'No health report found'}
        
        with open(HEALTH_REPORT_PATH, 'r') as f:
            report = json.load(f)
        
        return report
    
    def restart_service(self, service_name: str) -> Dict[str, Any]:
        """Request service restart (placeholder)"""
        logger.info(f"Restart requested for: {service_name}")
        
        # In production, this would interact with systemd/PM2
        # For now, just log the request
        
        return {
            'success': True,
            'service': service_name,
            'message': f'Restart requested for {service_name}. Use health_monitor.py to manage services.',
            'timestamp': datetime.now().isoformat()
        }
    
    def get_thresholds(self) -> Dict[str, Any]:
        """Get current health thresholds"""
        return {
            'thresholds': DEFAULT_THRESHOLDS,
            'config_path': str(HEALTH_CONFIG_PATH)
        }
    
    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """Return MCP tool definitions"""
        return [
            {
                'name': 'health_get_system',
                'description': 'Get current system health metrics (CPU, memory, disk)',
                'inputSchema': {
                    'type': 'object',
                    'properties': {}
                }
            },
            {
                'name': 'health_get_services',
                'description': 'Get status of all monitored services',
                'inputSchema': {
                    'type': 'object',
                    'properties': {}
                }
            },
            {
                'name': 'health_get_alerts',
                'description': 'Get recent health alerts',
                'inputSchema': {
                    'type': 'object',
                    'properties': {
                        'limit': {'type': 'integer', 'description': 'Max alerts to return'}
                    }
                }
            },
            {
                'name': 'health_get_report',
                'description': 'Get full health report from vault',
                'inputSchema': {
                    'type': 'object',
                    'properties': {}
                }
            },
            {
                'name': 'health_restart_service',
                'description': 'Request a service restart',
                'inputSchema': {
                    'type': 'object',
                    'properties': {
                        'service_name': {'type': 'string'}
                    },
                    'required': ['service_name']
                }
            },
            {
                'name': 'health_get_thresholds',
                'description': 'Get current health thresholds',
                'inputSchema': {
                    'type': 'object',
                    'properties': {}
                }
            }
        ]
    
    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call an MCP tool"""
        logger.info(f"Tool call: {name} with args: {arguments}")
        
        if name == 'health_get_system':
            return self.get_system_health()
        elif name == 'health_get_services':
            return self.get_service_status()
        elif name == 'health_get_alerts':
            return self.get_alerts(arguments.get('limit', 10))
        elif name == 'health_get_report':
            return self.get_health_report()
        elif name == 'health_restart_service':
            return self.restart_service(arguments.get('service_name', ''))
        elif name == 'health_get_thresholds':
            return self.get_thresholds()
        else:
            return {'error': f'Unknown tool: {name}'}


async def run_server():
    """Run the MCP server"""
    server = HealthMCPServer()
    logger.info(f"Health MCP Server starting: {server.server_name} v{server.version}")
    
    print("=" * 60)
    print("PLATINUM TIER - HEALTH MCP SERVER")
    print("=" * 60)
    print(f"Server: {server.server_name}")
    print(f"Version: {server.version}")
    print(f"Capabilities: {server.capabilities}")
    print("\nAvailable tools:")
    for tool in server.get_tool_definitions():
        print(f"  - {tool['name']}: {tool['description']}")
    print("\nServer running... (Ctrl+C to stop)")
    
    # Simple stdin command loop for testing
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("Server stopped")


def main():
    """Entry point"""
    # Ensure logs directory exists
    (PROJECT_ROOT / 'logs').mkdir(exist_ok=True)
    (PROJECT_ROOT / 'vault' / 'Updates').mkdir(parents=True, exist_ok=True)
    
    try:
        asyncio.run(run_server())
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
