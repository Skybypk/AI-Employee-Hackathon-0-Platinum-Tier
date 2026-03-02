#!/usr/bin/env python3
"""
Health Monitor - Platinum Tier
Monitors system health, agent status, and auto-restarts failed services
"""

import os
import sys
import time
import json
import psutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import logging
import threading
import socket

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/health_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('HealthMonitor')

# Configuration
HEALTH_CONFIG_PATH = Path(__file__).parent.parent / '.health_config.json'
HEALTH_REPORT_PATH = Path(__file__).parent.parent / 'vault' / 'Updates' / 'health_report.json'
PROJECT_ROOT = Path(__file__).parent.parent

# Services to monitor
SERVICES = [
    {'name': 'cloud-agent', 'script': 'agents/cloud/agent.py', 'type': 'python', 'restart_delay': 5},
    {'name': 'local-agent', 'script': 'agents/local/agent.py', 'type': 'python', 'restart_delay': 5},
    {'name': 'cloud-sync', 'script': 'scripts/cloud_sync_watcher.py', 'type': 'python', 'restart_delay': 3},
    {'name': 'sync-mcp', 'script': 'mcp/sync-mcp/server.py', 'type': 'python', 'restart_delay': 3},
    {'name': 'health-mcp', 'script': 'mcp/health-mcp/server.py', 'type': 'python', 'restart_delay': 3},
]

# Thresholds
THRESHOLDS = {
    'cpu_percent': 90,
    'memory_percent': 85,
    'disk_percent': 90,
    'response_timeout': 30,
}


class HealthState:
    """Tracks health state and history"""
    
    def __init__(self, config_path: Path):
        self.config_path = config_path
        self.state = self._load_state()
    
    def _load_state(self) -> Dict:
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {
            'services': {},
            'system': {},
            'last_check': None,
            'restart_count': {},
            'alerts': []
        }
    
    def save(self):
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w') as f:
            json.dump(self.state, f, indent=2, default=str)
    
    def update_service(self, name: str, status: str, pid: Optional[int] = None):
        self.state['services'][name] = {
            'status': status,
            'pid': pid,
            'last_seen': datetime.now().isoformat()
        }
        self.save()
    
    def increment_restart_count(self, name: str):
        count = self.state['restart_count'].get(name, 0) + 1
        self.state['restart_count'][name] = count
        self.save()
        return count
    
    def add_alert(self, level: str, message: str):
        alert = {
            'level': level,
            'message': message,
            'timestamp': datetime.now().isoformat()
        }
        self.state['alerts'].append(alert)
        # Keep only last 100 alerts
        self.state['alerts'] = self.state['alerts'][-100:]
        self.save()
    
    def update_system(self, cpu: float, memory: float, disk: float):
        self.state['system'] = {
            'cpu_percent': cpu,
            'memory_percent': memory,
            'disk_percent': disk,
            'timestamp': datetime.now().isoformat()
        }
        self.save()


class ProcessManager:
    """Manages service processes"""
    
    def __init__(self):
        self.processes: Dict[str, subprocess.Popen] = {}
        self.running = False
    
    def start_service(self, service: Dict) -> Optional[subprocess.Popen]:
        """Start a service"""
        try:
            script_path = PROJECT_ROOT / service['script']
            
            if not script_path.exists():
                logger.error(f"Script not found: {script_path}")
                return None
            
            # Start process
            process = subprocess.Popen(
                [sys.executable, str(script_path)],
                cwd=str(PROJECT_ROOT),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            
            self.processes[service['name']] = process
            logger.info(f"Started service: {service['name']} (PID: {process.pid})")
            return process
            
        except Exception as e:
            logger.error(f"Failed to start {service['name']}: {e}")
            return None
    
    def stop_service(self, name: str):
        """Stop a service"""
        if name in self.processes:
            process = self.processes[name]
            try:
                process.terminate()
                process.wait(timeout=5)
                logger.info(f"Stopped service: {name}")
            except Exception as e:
                logger.error(f"Error stopping {name}: {e}")
                try:
                    process.kill()
                except:
                    pass
            finally:
                del self.processes[name]
    
    def check_service_alive(self, name: str) -> bool:
        """Check if service is still running"""
        if name not in self.processes:
            return False
        
        process = self.processes[name]
        return process.poll() is None
    
    def stop_all(self):
        """Stop all services"""
        logger.info("Stopping all services...")
        for name in list(self.processes.keys()):
            self.stop_service(name)
        self.running = False


class HealthMonitor:
    """Main health monitor"""
    
    def __init__(self):
        self.health_state = HealthState(HEALTH_CONFIG_PATH)
        self.process_manager = ProcessManager()
        self.running = False
        self.check_interval = 10  # seconds
    
    def check_system_health(self) -> Dict:
        """Check system resource usage"""
        cpu = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory().percent
        disk = psutil.disk_usage(str(PROJECT_ROOT)).percent
        
        self.health_state.update_system(cpu, memory, disk)
        
        alerts = []
        if cpu > THRESHOLDS['cpu_percent']:
            alerts.append(('WARNING', f'High CPU usage: {cpu}%'))
        if memory > THRESHOLDS['memory_percent']:
            alerts.append(('WARNING', f'High memory usage: {memory}%'))
        if disk > THRESHOLDS['disk_percent']:
            alerts.append(('CRITICAL', f'Low disk space: {100-disk:.1f}% free'))
        
        for level, message in alerts:
            self.health_state.add_alert(level, message)
            logger.warning(message)
        
        return {
            'cpu': cpu,
            'memory': memory,
            'disk': disk,
            'alerts': alerts
        }
    
    def check_services(self):
        """Check all monitored services"""
        for service in SERVICES:
            name = service['name']
            is_alive = self.process_manager.check_service_alive(name)
            
            if is_alive:
                process = self.process_manager.processes[name]
                self.health_state.update_service(name, 'running', process.pid)
                logger.debug(f"Service {name} is running (PID: {process.pid})")
            else:
                # Service is down - attempt restart
                logger.warning(f"Service {name} is down, attempting restart...")
                restart_count = self.health_state.increment_restart_count(name)
                
                if restart_count > 5:
                    self.health_state.add_alert(
                        'CRITICAL',
                        f'Service {name} has restarted {restart_count} times - manual intervention needed'
                    )
                    logger.error(f"Service {name} exceeded restart limit")
                else:
                    # Restart with delay
                    time.sleep(service['restart_delay'])
                    process = self.process_manager.start_service(service)
                    if process:
                        self.health_state.update_service(name, 'running', process.pid)
                    else:
                        self.health_state.update_service(name, 'failed', None)
                        self.health_state.add_alert('ERROR', f'Failed to restart service: {name}')
    
    def save_health_report(self):
        """Save health report to vault"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'system': self.health_state.state['system'],
            'services': self.health_state.state['services'],
            'recent_alerts': self.health_state.state['alerts'][-10:],
            'restart_counts': self.health_state.state['restart_count']
        }
        
        HEALTH_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(HEALTH_REPORT_PATH, 'w') as f:
            json.dump(report, f, indent=2, default=str)
    
    def start_services(self):
        """Start all monitored services"""
        logger.info("Starting all monitored services...")
        for service in SERVICES:
            self.process_manager.start_service(service)
            time.sleep(2)  # Stagger starts
    
    def start(self):
        """Start health monitoring"""
        logger.info("Starting Health Monitor...")
        
        # Ensure logs directory exists
        (PROJECT_ROOT / 'logs').mkdir(exist_ok=True)
        
        # Start services
        self.start_services()
        self.process_manager.running = True
        self.running = True
        
        # Main monitoring loop
        try:
            while self.running:
                # Check system health
                self.check_system_health()
                
                # Check services
                self.check_services()
                
                # Save report
                self.save_health_report()
                
                # Wait for next check
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
            self.stop()
        except Exception as e:
            logger.error(f"Health monitor error: {e}")
            self.stop()
            raise
    
    def stop(self):
        """Stop health monitoring"""
        logger.info("Stopping Health Monitor...")
        self.running = False
        self.process_manager.stop_all()
        logger.info("Health Monitor stopped")


def main():
    """Entry point"""
    print("=" * 60)
    print("PLATINUM TIER - HEALTH MONITOR")
    print("=" * 60)
    
    monitor = HealthMonitor()
    
    try:
        monitor.start()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
