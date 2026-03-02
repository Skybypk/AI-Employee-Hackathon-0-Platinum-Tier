/**
 * PM2 Ecosystem Configuration
 * Platinum Tier - Personal AI Employee
 * 
 * Usage:
 *   pm2 start ecosystem.config.js
 *   pm2 save
 *   pm2 startup
 */

module.exports = {
  apps: [
    {
      name: 'platinum-cloud-agent',
      script: 'agents/cloud/agent.py',
      interpreter: 'python3',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '500M',
      env: {
        PYTHONUNBUFFERED: '1',
        AGENT_TYPE: 'cloud'
      },
      error_file: './logs/pm2-cloud-agent-error.log',
      out_file: './logs/pm2-cloud-agent-out.log',
      log_file: './logs/pm2-cloud-agent-combined.log',
      time: true
    },
    {
      name: 'platinum-local-agent',
      script: 'agents/local/agent.py',
      interpreter: 'python3',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '500M',
      env: {
        PYTHONUNBUFFERED: '1',
        AGENT_TYPE: 'local'
      },
      error_file: './logs/pm2-local-agent-error.log',
      out_file: './logs/pm2-local-agent-out.log',
      log_file: './logs/pm2-local-agent-combined.log',
      time: true
    },
    {
      name: 'platinum-cloud-sync',
      script: 'scripts/cloud_sync_watcher.py',
      interpreter: 'python3',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '300M',
      env: {
        PYTHONUNBUFFERED: '1',
        SYNC_MODE: 'git'
      },
      error_file: './logs/pm2-cloud-sync-error.log',
      out_file: './logs/pm2-cloud-sync-out.log',
      log_file: './logs/pm2-cloud-sync-combined.log',
      time: true
    },
    {
      name: 'platinum-health-monitor',
      script: 'scripts/health_monitor.py',
      interpreter: 'python3',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '300M',
      env: {
        PYTHONUNBUFFERED: '1'
      },
      error_file: './logs/pm2-health-monitor-error.log',
      out_file: './logs/pm2-health-monitor-out.log',
      log_file: './logs/pm2-health-monitor-combined.log',
      time: true
    },
    {
      name: 'platinum-sync-mcp',
      script: 'mcp/sync-mcp/server.py',
      interpreter: 'python3',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '200M',
      env: {
        PYTHONUNBUFFERED: '1',
        MCP_PORT: '8001'
      },
      error_file: './logs/pm2-sync-mcp-error.log',
      out_file: './logs/pm2-sync-mcp-out.log',
      log_file: './logs/pm2-sync-mcp-combined.log',
      time: true
    },
    {
      name: 'platinum-health-mcp',
      script: 'mcp/health-mcp/server.py',
      interpreter: 'python3',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '200M',
      env: {
        PYTHONUNBUFFERED: '1',
        MCP_PORT: '8002'
      },
      error_file: './logs/pm2-health-mcp-error.log',
      out_file: './logs/pm2-health-mcp-out.log',
      log_file: './logs/pm2-health-mcp-combined.log',
      time: true
    },
    {
      name: 'platinum-dashboard',
      script: 'npm',
      args: 'start',
      cwd: '.',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '1G',
      env: {
        NODE_ENV: 'production',
        PORT: '3000'
      },
      error_file: './logs/pm2-dashboard-error.log',
      out_file: './logs/pm2-dashboard-out.log',
      log_file: './logs/pm2-dashboard-combined.log',
      time: true
    }
  ]
};
