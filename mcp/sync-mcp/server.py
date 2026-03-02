#!/usr/bin/env python3
"""
Sync MCP Server - Platinum Tier
Provides vault synchronization capabilities via MCP protocol
"""

import os
import sys
import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/sync-mcp.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('SyncMCP')

# Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
VAULT_ROOT = PROJECT_ROOT / 'vault'
SYNC_CONFIG_PATH = PROJECT_ROOT / '.sync_config.json'


class SyncMCPServer:
    """MCP Server for vault synchronization"""
    
    def __init__(self):
        self.server_name = 'sync-mcp'
        self.version = '1.0.0'
        self.capabilities = {
            'sync': True,
            'status': True,
            'claim': True,
            'release': True
        }
    
    async def get_sync_status(self) -> Dict[str, Any]:
        """Get current sync status"""
        config = {}
        if SYNC_CONFIG_PATH.exists():
            with open(SYNC_CONFIG_PATH, 'r') as f:
                config = json.load(f)
        
        # Count files in each directory
        file_counts = {}
        for dir_name in ['Cloud_Drafts', 'Signals', 'Updates', 'In_Progress/local', 'In_Progress/cloud']:
            dir_path = VAULT_ROOT / dir_name
            if dir_path.exists():
                file_counts[dir_name] = len(list(dir_path.glob('*.json')))
        
        return {
            'sync_mode': config.get('sync_mode', 'git'),
            'last_sync': config.get('last_sync'),
            'file_counts': file_counts,
            'vault_path': str(VAULT_ROOT),
            'protected_patterns': ['.env', '*.key', '*.pem', '*.secret', 'credentials.json']
        }
    
    async def trigger_sync(self, directory: str = 'all') -> Dict[str, Any]:
        """Trigger a manual sync"""
        logger.info(f"Manual sync triggered for: {directory}")
        
        # Update sync timestamp
        config = {}
        if SYNC_CONFIG_PATH.exists():
            with open(SYNC_CONFIG_PATH, 'r') as f:
                config = json.load(f)
        
        config['last_manual_sync'] = datetime.now().isoformat()
        config['last_sync'] = datetime.now().isoformat()
        
        SYNC_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(SYNC_CONFIG_PATH, 'w') as f:
            json.dump(config, f, indent=2)
        
        return {
            'success': True,
            'synced_at': config['last_sync'],
            'directory': directory
        }
    
    async def claim_file(self, file_path: str, claimed_by: str) -> Dict[str, Any]:
        """Claim a file for editing (A2A claim-by-move rule)"""
        config = {}
        if SYNC_CONFIG_PATH.exists():
            with open(SYNC_CONFIG_PATH, 'r') as f:
                config = json.load(f)
        
        if 'files' not in config:
            config['files'] = {}
        
        config['files'][file_path] = {
            'claimed_by': claimed_by,
            'claimed_at': datetime.now().isoformat()
        }
        
        with open(SYNC_CONFIG_PATH, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"File claimed: {file_path} by {claimed_by}")
        
        return {
            'success': True,
            'file': file_path,
            'claimed_by': claimed_by
        }
    
    async def release_file(self, file_path: str) -> Dict[str, Any]:
        """Release a file claim"""
        config = {}
        if SYNC_CONFIG_PATH.exists():
            with open(SYNC_CONFIG_PATH, 'r') as f:
                config = json.load(f)
        
        if 'files' in config and file_path in config['files']:
            del config['files'][file_path]
            with open(SYNC_CONFIG_PATH, 'w') as f:
                json.dump(config, f, indent=2)
            logger.info(f"File released: {file_path}")
        
        return {
            'success': True,
            'file': file_path
        }
    
    async def get_file_claims(self) -> Dict[str, Any]:
        """Get all current file claims"""
        config = {}
        if SYNC_CONFIG_PATH.exists():
            with open(SYNC_CONFIG_PATH, 'r') as f:
                config = json.load(f)
        
        return {
            'claims': config.get('files', {})
        }
    
    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """Return MCP tool definitions"""
        return [
            {
                'name': 'sync_get_status',
                'description': 'Get current vault synchronization status',
                'inputSchema': {
                    'type': 'object',
                    'properties': {}
                }
            },
            {
                'name': 'sync_trigger',
                'description': 'Trigger a manual vault sync',
                'inputSchema': {
                    'type': 'object',
                    'properties': {
                        'directory': {
                            'type': 'string',
                            'description': 'Directory to sync (default: all)'
                        }
                    }
                }
            },
            {
                'name': 'sync_claim_file',
                'description': 'Claim a file for editing (A2A claim-by-move)',
                'inputSchema': {
                    'type': 'object',
                    'properties': {
                        'file_path': {'type': 'string'},
                        'claimed_by': {'type': 'string'}
                    },
                    'required': ['file_path', 'claimed_by']
                }
            },
            {
                'name': 'sync_release_file',
                'description': 'Release a file claim',
                'inputSchema': {
                    'type': 'object',
                    'properties': {
                        'file_path': {'type': 'string'}
                    },
                    'required': ['file_path']
                }
            },
            {
                'name': 'sync_get_claims',
                'description': 'Get all current file claims',
                'inputSchema': {
                    'type': 'object',
                    'properties': {}
                }
            }
        ]
    
    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call an MCP tool"""
        logger.info(f"Tool call: {name} with args: {arguments}")
        
        if name == 'sync_get_status':
            return await self.get_sync_status()
        elif name == 'sync_trigger':
            return await self.trigger_sync(arguments.get('directory', 'all'))
        elif name == 'sync_claim_file':
            return await self.claim_file(
                arguments.get('file_path', ''),
                arguments.get('claimed_by', '')
            )
        elif name == 'sync_release_file':
            return await self.release_file(arguments.get('file_path', ''))
        elif name == 'sync_get_claims':
            return await self.get_file_claims()
        else:
            return {'error': f'Unknown tool: {name}'}


async def run_server():
    """Run the MCP server"""
    server = SyncMCPServer()
    logger.info(f"Sync MCP Server starting: {server.server_name} v{server.version}")
    
    print("=" * 60)
    print("PLATINUM TIER - SYNC MCP SERVER")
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
    
    try:
        asyncio.run(run_server())
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
