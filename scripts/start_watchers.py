#!/usr/bin/env python3
"""
Start Watchers - Platinum Tier
Starts all watcher scripts as background processes
"""

import os
import sys
import subprocess
import time
from pathlib import Path
from typing import List, Dict

PROJECT_ROOT = Path(__file__).parent.parent

WATCHERS = [
    {
        'name': 'Cloud Sync Watcher',
        'script': 'scripts/cloud_sync_watcher.py',
        'log': 'logs/watcher-cloud-sync.log'
    },
    {
        'name': 'Health Monitor',
        'script': 'scripts/health_monitor.py',
        'log': 'logs/watcher-health.log'
    }
]


def start_watcher(watcher: Dict) -> subprocess.Popen:
    """Start a watcher process"""
    log_path = PROJECT_ROOT / watcher['log']
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    script_path = PROJECT_ROOT / watcher['script']
    
    with open(log_path, 'w') as log_file:
        process = subprocess.Popen(
            [sys.executable, str(script_path)],
            cwd=str(PROJECT_ROOT),
            stdout=log_file,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
    
    return process


def main():
    """Main function"""
    print("=" * 60)
    print("PLATINUM TIER - STARTING WATCHERS")
    print("=" * 60)
    
    processes: List[subprocess.Popen] = []
    
    for watcher in WATCHERS:
        print(f"Starting {watcher['name']}...")
        try:
            process = start_watcher(watcher)
            processes.append(process)
            print(f"  ✓ Started (PID: {process.pid})")
            time.sleep(1)  # Stagger starts
        except Exception as e:
            print(f"  ✗ Failed: {e}")
    
    print("\nAll watchers started!")
    print("Press Ctrl+C to stop all watchers")
    
    try:
        for process in processes:
            process.wait()
    except KeyboardInterrupt:
        print("\nStopping watchers...")
        for process in processes:
            process.terminate()
        print("All watchers stopped")


if __name__ == '__main__':
    main()
