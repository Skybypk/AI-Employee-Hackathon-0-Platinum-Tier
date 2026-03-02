#!/usr/bin/env python3
"""
Cloud Agent - Platinum Tier
Handles: Email triage, social post drafts, scheduling, cloud-based tasks
Runs on cloud VM, syncs via vault
"""

import os
import sys
import time
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/cloud_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('CloudAgent')

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
VAULT_ROOT = PROJECT_ROOT / 'vault'
CLOUD_DRAFTS = VAULT_ROOT / 'Cloud_Drafts'
SIGNALS = VAULT_ROOT / 'Signals'
IN_PROGRESS_CLOUD = VAULT_ROOT / 'In_Progress' / 'cloud'
IN_PROGRESS_LOCAL = VAULT_ROOT / 'In_Progress' / 'local'

# Ensure directories exist
for d in [CLOUD_DRAFTS, SIGNALS, IN_PROGRESS_CLOUD, IN_PROGRESS_LOCAL]:
    d.mkdir(parents=True, exist_ok=True)


@dataclass
class Task:
    """Represents a task in the system"""
    id: str
    type: str  # email, social, schedule, etc.
    status: str  # pending, in_progress, awaiting_approval, completed, failed
    content: Dict
    created_at: str
    updated_at: str
    assigned_to: str = 'cloud'
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class CloudAgent:
    """
    Cloud Agent - Handles cloud-based tasks
    Work Zone: Email triage, social post drafts, scheduling
    """
    
    def __init__(self):
        self.agent_id = 'cloud-agent-001'
        self.capabilities = ['email_triage', 'social_drafts', 'scheduling', 'research']
        self.running = True
        self.processed_tasks: List[str] = []
        logger.info(f"Cloud Agent initialized: {self.agent_id}")
    
    def create_task_file(self, task: Task) -> Path:
        """Create a task file in the appropriate directory"""
        if task.status == 'pending':
            dir_path = CLOUD_DRAFTS
        elif task.status == 'in_progress':
            dir_path = IN_PROGRESS_CLOUD
        else:
            dir_path = CLOUD_DRAFTS
        
        file_path = dir_path / f"{task.id}.json"
        with open(file_path, 'w') as f:
            json.dump(asdict(task), f, indent=2)
        
        logger.info(f"Created task file: {file_path}")
        return file_path
    
    def read_signal(self, signal_file: Path) -> Optional[Task]:
        """Read a signal file and convert to task"""
        try:
            with open(signal_file, 'r') as f:
                data = json.load(f)
            
            task = Task(
                id=data.get('id', f"task-{datetime.now().strftime('%Y%m%d%H%M%S')}"),
                type=data.get('type', 'general'),
                status='pending',
                content=data.get('content', {}),
                created_at=datetime.now().isoformat(),
                updated_at=datetime.now().isoformat(),
                assigned_to='cloud',
                metadata=data.get('metadata', {})
            )
            return task
        except Exception as e:
            logger.error(f"Error reading signal {signal_file}: {e}")
            return None
    
    # ==================== EMAIL TRIAGE ====================
    
    def triage_email(self, email_data: Dict) -> Task:
        """
        Triage incoming email and categorize
        Returns task with priority and suggested action
        """
        logger.info(f"Triage email: {email_data.get('subject', 'No subject')}")
        
        # Simple categorization logic (can be enhanced with AI)
        subject = email_data.get('subject', '').lower()
        sender = email_data.get('from', '').lower()
        
        priority = 'normal'
        action = 'review'
        category = 'general'
        
        # Priority rules
        if any(word in subject for word in ['urgent', 'asap', 'critical']):
            priority = 'high'
        elif any(word in subject for word in ['newsletter', 'promo']):
            priority = 'low'
            action = 'archive'
        
        # Category rules
        if 'invoice' in subject or 'payment' in subject:
            category = 'finance'
            action = 'forward_to_local'
        elif 'meeting' in subject or 'schedule' in subject:
            category = 'calendar'
            action = 'schedule'
        elif 'unsubscribe' in sender:
            category = 'spam'
            action = 'archive'
        
        task = Task(
            id=f"email-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            type='email_triage',
            status='pending',
            content={
                'email': email_data,
                'priority': priority,
                'category': category,
                'suggested_action': action
            },
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            assigned_to='cloud'
        )
        
        return task
    
    # ==================== SOCIAL POST DRAFTS ====================
    
    def create_social_draft(self, platform: str, content: str, metadata: Dict = None) -> Task:
        """Create a social media post draft"""
        logger.info(f"Creating {platform} draft")
        
        task = Task(
            id=f"social-{platform}-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            type='social_draft',
            status='awaiting_approval',
            content={
                'platform': platform,
                'content': content,
                'hashtags': metadata.get('hashtags', []) if metadata else [],
                'scheduled_time': metadata.get('scheduled_time') if metadata else None,
                'media': metadata.get('media', []) if metadata else []
            },
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            assigned_to='cloud',
            metadata={'requires_local_approval': True}
        )
        
        return task
    
    # ==================== SCHEDULING ====================
    
    def schedule_task(self, task_type: str, details: Dict, scheduled_time: str) -> Task:
        """Schedule a task for future execution"""
        logger.info(f"Scheduling {task_type} for {scheduled_time}")
        
        task = Task(
            id=f"schedule-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            type='scheduled_task',
            status='pending',
            content={
                'task_type': task_type,
                'details': details,
                'scheduled_time': scheduled_time
            },
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            assigned_to='cloud',
            metadata={'scheduled': True}
        )
        
        return task
    
    # ==================== A2A COMMUNICATION ====================
    
    def send_to_local(self, task: Task) -> Path:
        """
        Send task to Local Agent for approval/action
        Uses claim-by-move rule: move file to local in_progress
        """
        task.status = 'awaiting_approval'
        task.assigned_to = 'local'
        task.updated_at = datetime.now().isoformat()
        
        # Move to local in_progress (A2A handoff)
        file_path = IN_PROGRESS_LOCAL / f"{task.id}.json"
        with open(file_path, 'w') as f:
            json.dump(asdict(task), f, indent=2)
        
        logger.info(f"Sent to Local Agent: {task.id}")
        return file_path
    
    def receive_from_local(self, task_file: Path) -> Optional[Task]:
        """Receive completed task back from Local Agent"""
        try:
            with open(task_file, 'r') as f:
                data = json.load(f)
            
            task = Task(**data)
            logger.info(f"Received completed task from Local: {task.id}")
            return task
        except Exception as e:
            logger.error(f"Error receiving task from local: {e}")
            return None
    
    # ==================== MAIN LOOP ====================
    
    def process_signals(self):
        """Process incoming signals"""
        for signal_file in SIGNALS.glob('*.json'):
            if signal_file.stem in self.processed_tasks:
                continue
            
            task = self.read_signal(signal_file)
            if task:
                logger.info(f"Processing signal: {task.type}")
                
                if task.type == 'email':
                    processed = self.triage_email(task.content)
                    self.create_task_file(processed)
                elif task.type == 'social':
                    processed = self.create_social_draft(
                        task.content.get('platform', 'twitter'),
                        task.content.get('content', ''),
                        task.content.get('metadata')
                    )
                    self.create_task_file(processed)
                else:
                    self.create_task_file(task)
                
                self.processed_tasks.append(signal_file.stem)
    
    def check_scheduled_tasks(self):
        """Check and execute scheduled tasks"""
        now = datetime.now()
        
        for task_file in IN_PROGRESS_CLOUD.glob('*.json'):
            try:
                with open(task_file, 'r') as f:
                    data = json.load(f)
                
                if data.get('metadata', {}).get('scheduled'):
                    scheduled_time = data.get('content', {}).get('scheduled_time')
                    if scheduled_time:
                        sched_dt = datetime.fromisoformat(scheduled_time)
                        if sched_dt <= now:
                            logger.info(f"Executing scheduled task: {data.get('id')}")
                            # Execute task logic here
                            
            except Exception as e:
                logger.error(f"Error checking scheduled task: {e}")
    
    def run(self):
        """Main agent loop"""
        logger.info("Cloud Agent starting main loop...")
        
        while self.running:
            try:
                # Process incoming signals
                self.process_signals()
                
                # Check scheduled tasks
                self.check_scheduled_tasks()
                
                # Wait before next iteration
                time.sleep(5)
                
            except KeyboardInterrupt:
                logger.info("Received shutdown signal")
                self.running = False
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                time.sleep(5)
        
        logger.info("Cloud Agent stopped")
    
    def stop(self):
        """Stop the agent"""
        self.running = False


def main():
    """Entry point"""
    print("=" * 60)
    print("PLATINUM TIER - CLOUD AGENT")
    print("Work Zone: Email Triage, Social Drafts, Scheduling")
    print("=" * 60)
    
    agent = CloudAgent()
    
    try:
        agent.run()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
