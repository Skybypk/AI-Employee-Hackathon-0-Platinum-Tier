#!/usr/bin/env python3
"""
Cloud Sync Watcher - Platinum Tier
Monitors vault changes and syncs between local and cloud using Git/Syncthing
Security: NEVER syncs .env files or secrets
"""

import os
import sys
import time
import json
import hashlib
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import logging
import threading
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent, FileCreatedEvent, FileDeletedEvent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/cloud_sync.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('CloudSyncWatcher')

# Vault structure
VAULT_ROOT = Path(__file__).parent.parent / 'vault'
SYNC_CONFIG_PATH = Path(__file__).parent.parent / '.sync_config.json'
LOCAL_ONLY_DIRS = ['In_Progress/local']
CLOUD_SYNC_DIRS = ['Cloud_Drafts', 'Signals', 'Updates', 'In_Progress/cloud']

# Files that should NEVER be synced
PROTECTED_PATTERNS = ['.env', '*.key', '*.pem', '*.secret', 'credentials.json', '.gitignore']


class SyncState:
    """Tracks sync state for conflict resolution"""
    def __init__(self, config_path: Path):
        self.config_path = config_path
        self.state = self._load_state()
    
    def _load_state(self) -> Dict:
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {'files': {}, 'last_sync': None, 'sync_mode': 'git'}
    
    def save(self):
        with open(self.config_path, 'w') as f:
            json.dump(self.state, f, indent=2)
    
    def get_file_hash(self, path: str) -> Optional[str]:
        return self.state['files'].get(str(path), {}).get('hash')
    
    def set_file_hash(self, path: str, hash_val: str, claimed_by: str):
        self.state['files'][str(path)] = {
            'hash': hash_val,
            'claimed_by': claimed_by,
            'claimed_at': datetime.now().isoformat()
        }
        self.save()
    
    def clear_claim(self, path: str):
        if str(path) in self.state['files']:
            del self.state['files'][str(path)]
            self.save()


def calculate_file_hash(file_path: Path) -> str:
    """Calculate SHA256 hash of file content"""
    hasher = hashlib.sha256()
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hasher.update(chunk)
        return hasher.hexdigest()
    except Exception as e:
        logger.error(f"Error hashing {file_path}: {e}")
        return ""


def is_protected_file(file_path: Path) -> bool:
    """Check if file should never be synced"""
    name = file_path.name
    for pattern in PROTECTED_PATTERNS:
        if pattern.startswith('*'):
            if name.endswith(pattern[1:]):
                return True
        else:
            if name == pattern:
                return True
    return False


def should_sync_directory(dir_path: Path) -> bool:
    """Check if directory is in sync-allowed list"""
    rel_path = str(dir_path.relative_to(VAULT_ROOT))
    for sync_dir in CLOUD_SYNC_DIRS:
        if rel_path.startswith(sync_dir) or rel_path == sync_dir:
            return True
    return False


class VaultEventHandler(FileSystemEventHandler):
    """Handles vault file system events"""
    
    def __init__(self, sync_state: SyncState, sync_mode: str = 'git'):
        self.sync_state = sync_state
        self.sync_mode = sync_mode
        self.pending_changes: List[Path] = []
        self.debounce_timer: Optional[threading.Timer] = None
        self.debounce_seconds = 2
    
    def _debounce_sync(self, file_path: Path):
        """Debounce rapid file changes"""
        if self.debounce_timer:
            self.debounce_timer.cancel()
        
        if file_path not in self.pending_changes:
            self.pending_changes.append(file_path)
        
        self.debounce_timer = threading.Timer(self.debounce_seconds, self._execute_sync)
        self.debounce_timer.start()
    
    def _execute_sync(self):
        """Execute sync for all pending changes"""
        if not self.pending_changes:
            return
        
        logger.info(f"Syncing {len(self.pending_changes)} file(s)...")
        
        for file_path in self.pending_changes:
            try:
                self._sync_file(file_path)
            except Exception as e:
                logger.error(f"Error syncing {file_path}: {e}")
        
        self.pending_changes.clear()
        self.sync_state.state['last_sync'] = datetime.now().isoformat()
        self.sync_state.save()
    
    def _sync_file(self, file_path: Path):
        """Sync a single file based on mode"""
        if is_protected_file(file_path):
            logger.warning(f"Skipping protected file: {file_path}")
            return
        
        if not should_sync_directory(file_path.parent):
            logger.debug(f"Skipping non-sync directory: {file_path}")
            return
        
        file_hash = calculate_file_hash(file_path)
        rel_path = str(file_path.relative_to(VAULT_ROOT))
        
        # A2A Claim-by-Move Rule
        existing_claim = self.sync_state.get_file_hash(rel_path)
        if existing_claim and existing_claim != file_hash:
            logger.info(f"File changed, clearing previous claim: {rel_path}")
            self.sync_state.clear_claim(rel_path)
        
        if self.sync_mode == 'git':
            self._sync_via_git(file_path)
        elif self.sync_mode == 'syncthing':
            self._sync_via_syncthing(file_path)
        else:
            logger.warning(f"Unknown sync mode: {self.sync_mode}")
    
    def _sync_via_git(self, file_path: Path):
        """Sync file using Git"""
        try:
            repo_root = VAULT_ROOT.parent
            rel_path = file_path.relative_to(repo_root)
            
            # Stage and commit
            subprocess.run(['git', 'add', str(rel_path)], cwd=repo_root, check=True, capture_output=True)
            
            # Check if there are changes to commit
            result = subprocess.run(
                ['git', 'diff', '--cached', '--quiet'],
                cwd=repo_root,
                capture_output=True
            )
            
            if result.returncode != 0:  # There are staged changes
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                subprocess.run(
                    ['git', 'commit', '-m', f'[Auto-Sync] {rel_path} - {timestamp}'],
                    cwd=repo_root,
                    check=True,
                    capture_output=True
                )
                logger.info(f"Git committed: {rel_path}")
                
                # Push to remote (if configured)
                subprocess.run(['git', 'push'], cwd=repo_root, capture_output=True)
                
        except subprocess.CalledProcessError as e:
            logger.error(f"Git sync error: {e.stderr.decode() if e.stderr else str(e)}")
        except Exception as e:
            logger.error(f"Git sync error: {e}")
    
    def _sync_via_syncthing(self, file_path: Path):
        """Sync file using Syncthing (file already in synced folder)"""
        # Syncthing handles this automatically, just log
        logger.info(f"Syncthing will sync: {file_path}")
    
    def on_modified(self, event):
        if isinstance(event, FileModifiedEvent) and not event.is_directory:
            file_path = Path(event.src_path)
            logger.info(f"File modified: {file_path}")
            self._debounce_sync(file_path)
    
    def on_created(self, event):
        if isinstance(event, FileCreatedEvent) and not event.is_directory:
            file_path = Path(event.src_path)
            logger.info(f"File created: {file_path}")
            self._debounce_sync(file_path)
    
    def on_deleted(self, event):
        if isinstance(event, FileDeletedEvent) and not event.is_directory:
            file_path = Path(event.src_path)
            logger.info(f"File deleted: {file_path}")
            rel_path = str(file_path.relative_to(VAULT_ROOT)) if file_path.is_relative_to(VAULT_ROOT) else str(file_path)
            self.sync_state.clear_claim(rel_path)


class CloudSyncWatcher:
    """Main watcher orchestrator"""
    
    def __init__(self, vault_root: Path = VAULT_ROOT):
        self.vault_root = vault_root
        self.sync_state = SyncState(SYNC_CONFIG_PATH)
        self.observer: Optional[Observer] = None
        self.running = False
    
    def start(self):
        """Start watching vault directories"""
        logger.info("Starting Cloud Sync Watcher...")
        
        # Ensure logs directory exists
        (Path(__file__).parent.parent / 'logs').mkdir(exist_ok=True)
        
        event_handler = VaultEventHandler(self.sync_state, self.sync_state.state.get('sync_mode', 'git'))
        self.observer = Observer()
        
        # Watch all sync-enabled directories
        for sync_dir in CLOUD_SYNC_DIRS:
            dir_path = self.vault_root / sync_dir
            dir_path.mkdir(parents=True, exist_ok=True)
            self.observer.schedule(event_handler, str(dir_path), recursive=True)
            logger.info(f"Watching: {dir_path}")
        
        # Watch Signals and Updates
        for signal_dir in ['Signals', 'Updates']:
            dir_path = self.vault_root / signal_dir
            dir_path.mkdir(parents=True, exist_ok=True)
            self.observer.schedule(event_handler, str(dir_path), recursive=False)
        
        self.observer.start()
        self.running = True
        logger.info("Cloud Sync Watcher started successfully")
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop watching"""
        logger.info("Stopping Cloud Sync Watcher...")
        self.running = False
        if self.observer:
            self.observer.stop()
            self.observer.join()
        logger.info("Cloud Sync Watcher stopped")


def main():
    """Entry point"""
    print("=" * 60)
    print("PLATINUM TIER - CLOUD SYNC WATCHER")
    print("=" * 60)
    
    watcher = CloudSyncWatcher()
    
    try:
        watcher.start()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
