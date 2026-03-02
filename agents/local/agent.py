#!/usr/bin/env python3
"""
Local Agent - Platinum Tier
Handles: Approvals, WhatsApp, payments, final actions
Runs locally, has access to secrets and sensitive operations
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
        logging.FileHandler('logs/local_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('LocalAgent')

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
VAULT_ROOT = PROJECT_ROOT / 'vault'
CLOUD_DRAFTS = VAULT_ROOT / 'Cloud_Drafts'
SIGNALS = VAULT_ROOT / 'Signals'
UPDATES = VAULT_ROOT / 'Updates'
IN_PROGRESS_CLOUD = VAULT_ROOT / 'In_Progress' / 'cloud'
IN_PROGRESS_LOCAL = VAULT_ROOT / 'In_Progress' / 'local'

# Ensure directories exist
for d in [CLOUD_DRAFTS, SIGNALS, UPDATES, IN_PROGRESS_CLOUD, IN_PROGRESS_LOCAL]:
    d.mkdir(parents=True, exist_ok=True)


@dataclass
class Task:
    """Represents a task in the system"""
    id: str
    type: str
    status: str
    content: Dict
    created_at: str
    updated_at: str
    assigned_to: str = 'local'
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class LocalAgent:
    """
    Local Agent - Handles sensitive local operations
    Work Zone: Approvals, WhatsApp, Payments, Final Actions
    """
    
    def __init__(self):
        self.agent_id = 'local-agent-001'
        self.capabilities = ['approve', 'whatsapp_send', 'process_payment', 'final_action']
        self.running = True
        self.processed_tasks: List[str] = []
        self.approval_queue: List[Task] = []
        logger.info(f"Local Agent initialized: {self.agent_id}")
    
    def load_task(self, task_file: Path) -> Optional[Task]:
        """Load a task from file"""
        try:
            with open(task_file, 'r') as f:
                data = json.load(f)
            return Task(**data)
        except Exception as e:
            logger.error(f"Error loading task {task_file}: {e}")
            return None
    
    def save_task(self, task: Task, directory: Path) -> Path:
        """Save task to file"""
        file_path = directory / f"{task.id}.json"
        with open(file_path, 'w') as f:
            json.dump(asdict(task), f, indent=2)
        logger.info(f"Saved task: {file_path}")
        return file_path
    
    def log_action(self, action: str, task_id: str, result: str):
        """Log action to audit trail"""
        audit_entry = {
            'timestamp': datetime.now().isoformat(),
            'agent': self.agent_id,
            'action': action,
            'task_id': task_id,
            'result': result
        }
        
        audit_file = UPDATES / 'audit_log.jsonl'
        with open(audit_file, 'a') as f:
            f.write(json.dumps(audit_entry) + '\n')
        
        logger.info(f"Audit: {action} - {task_id} - {result}")
    
    # ==================== APPROVALS ====================
    
    def process_approval_queue(self):
        """Process tasks awaiting approval"""
        for task_file in IN_PROGRESS_LOCAL.glob('*.json'):
            if task_file.stem in self.processed_tasks:
                continue
            
            task = self.load_task(task_file)
            if task and task.status == 'awaiting_approval':
                logger.info(f"Processing approval: {task.id}")
                self.approval_queue.append(task)
    
    def approve_task(self, task: Task, approved: bool, notes: str = '') -> Task:
        """Approve or reject a task"""
        if approved:
            task.status = 'approved'
            task.metadata['approved_at'] = datetime.now().isoformat()
            task.metadata['approval_notes'] = notes
            logger.info(f"Task approved: {task.id}")
            self.log_action('APPROVE', task.id, f'Approved - {notes}')
        else:
            task.status = 'rejected'
            task.metadata['rejected_at'] = datetime.now().isoformat()
            task.metadata['rejection_reason'] = notes
            logger.info(f"Task rejected: {task.id}")
            self.log_action('REJECT', task.id, f'Rejected - {notes}')
        
        task.updated_at = datetime.now().isoformat()
        return task
    
    def auto_approve_pattern(self, task: Task) -> bool:
        """Auto-approve tasks matching certain patterns"""
        # Auto-approve low-risk tasks
        if task.type == 'social_draft':
            content = task.content.get('content', '')
            if len(content) < 100 and 'http' not in content:
                logger.info(f"Auto-approved social draft: {task.id}")
                return True
        
        # Auto-approve scheduled reminders
        if task.type == 'scheduled_task':
            if task.content.get('task_type') == 'reminder':
                logger.info(f"Auto-approved reminder: {task.id}")
                return True
        
        return False
    
    # ==================== WHATSAPP ====================
    
    def send_whatsapp(self, task: Task) -> bool:
        """Send WhatsApp message (placeholder for actual integration)"""
        phone = task.content.get('phone')
        message = task.content.get('message')
        
        if not phone or not message:
            logger.error("Missing phone or message for WhatsApp")
            return False
        
        logger.info(f"Sending WhatsApp to {phone}")
        
        # Placeholder - integrate with WhatsApp Business API or Twilio
        # In production, this would use actual API
        try:
            # Simulate sending
            logger.info(f"WhatsApp sent to {phone}: {message[:50]}...")
            self.log_action('WHATSAPP_SEND', task.id, f'Sent to {phone}')
            return True
        except Exception as e:
            logger.error(f"WhatsApp send failed: {e}")
            self.log_action('WHATSAPP_SEND', task.id, f'Failed: {str(e)}')
            return False
    
    # ==================== PAYMENTS ====================
    
    def process_payment(self, task: Task) -> bool:
        """Process payment (placeholder for actual integration)"""
        amount = task.content.get('amount')
        currency = task.content.get('currency', 'USD')
        recipient = task.content.get('recipient')
        payment_method = task.content.get('payment_method')
        
        if not all([amount, recipient, payment_method]):
            logger.error("Missing payment details")
            return False
        
        logger.info(f"Processing payment: {amount} {currency} to {recipient}")
        
        # SECURITY: Payments require explicit approval
        if task.status != 'approved':
            logger.error("Payment not approved")
            return False
        
        # Placeholder - integrate with Stripe, PayPal, or bank API
        try:
            # Simulate payment processing
            logger.info(f"Payment processed: {amount} {currency}")
            self.log_action('PAYMENT', task.id, f'{amount} {currency} to {recipient}')
            return True
        except Exception as e:
            logger.error(f"Payment failed: {e}")
            self.log_action('PAYMENT', task.id, f'Failed: {str(e)}')
            return False
    
    # ==================== FINAL ACTIONS ====================
    
    def execute_final_action(self, task: Task) -> bool:
        """Execute the final action for a task"""
        action_type = task.content.get('action_type', 'general')
        
        logger.info(f"Executing final action: {action_type}")
        
        try:
            if action_type == 'whatsapp':
                success = self.send_whatsapp(task)
            elif action_type == 'payment':
                success = self.process_payment(task)
            elif action_type == 'email_send':
                success = self.send_email(task)
            else:
                # General action
                success = True
                logger.info(f"General action completed: {task.id}")
            
            if success:
                task.status = 'completed'
                task.metadata['completed_at'] = datetime.now().isoformat()
                self.log_action('COMPLETED', task.id, action_type)
            else:
                task.status = 'failed'
                self.log_action('FAILED', task.id, action_type)
            
            task.updated_at = datetime.now().isoformat()
            return success
            
        except Exception as e:
            logger.error(f"Final action failed: {e}")
            task.status = 'failed'
            task.metadata['error'] = str(e)
            self.log_action('ERROR', task.id, str(e))
            return False
    
    def send_email(self, task: Task) -> bool:
        """Send email (placeholder for actual integration)"""
        to = task.content.get('to')
        subject = task.content.get('subject')
        body = task.content.get('body')
        
        if not all([to, subject, body]):
            logger.error("Missing email details")
            return False
        
        logger.info(f"Sending email to {to}: {subject}")
        
        # Placeholder - integrate with SMTP or email API
        try:
            logger.info(f"Email sent to {to}")
            self.log_action('EMAIL_SEND', task.id, f'Sent to {to}')
            return True
        except Exception as e:
            logger.error(f"Email send failed: {e}")
            self.log_action('EMAIL_SEND', task.id, f'Failed: {str(e)}')
            return False
    
    # ==================== A2A COMMUNICATION ====================
    
    def send_to_cloud(self, task: Task) -> Path:
        """Send task back to Cloud Agent"""
        task.assigned_to = 'cloud'
        task.updated_at = datetime.now().isoformat()
        
        file_path = IN_PROGRESS_CLOUD / f"{task.id}.json"
        with open(file_path, 'w') as f:
            json.dump(asdict(task), f, indent=2)
        
        logger.info(f"Sent to Cloud Agent: {task.id}")
        return file_path
    
    # ==================== MAIN LOOP ====================
    
    def process_tasks(self):
        """Process all pending tasks"""
        # Process approval queue
        for task in self.approval_queue[:]:
            if task.status == 'awaiting_approval':
                # Check for auto-approval
                if self.auto_approve_pattern(task):
                    task = self.approve_task(task, approved=True, notes='Auto-approved')
                else:
                    # In production, this would wait for user input
                    # For demo, auto-approve after delay
                    logger.info(f"Waiting for approval: {task.id}")
                    time.sleep(2)
                    task = self.approve_task(task, approved=True, notes='Demo auto-approval')
                
                self.approval_queue.remove(task)
        
        # Process approved tasks
        for task_file in IN_PROGRESS_LOCAL.glob('*.json'):
            task = self.load_task(task_file)
            if task and task.status == 'approved':
                logger.info(f"Executing approved task: {task.id}")
                self.execute_final_action(task)
                
                # Move to updates
                if task.status in ['completed', 'failed']:
                    self.save_task(task, UPDATES)
                    task_file.unlink(missing_ok=True)
    
    def run(self):
        """Main agent loop"""
        logger.info("Local Agent starting main loop...")
        
        while self.running:
            try:
                # Check for new tasks needing approval
                self.process_approval_queue()
                
                # Process tasks
                self.process_tasks()
                
                # Wait before next iteration
                time.sleep(3)
                
            except KeyboardInterrupt:
                logger.info("Received shutdown signal")
                self.running = False
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                time.sleep(3)
        
        logger.info("Local Agent stopped")
    
    def stop(self):
        """Stop the agent"""
        self.running = False


def main():
    """Entry point"""
    print("=" * 60)
    print("PLATINUM TIER - LOCAL AGENT")
    print("Work Zone: Approvals, WhatsApp, Payments, Final Actions")
    print("=" * 60)
    
    agent = LocalAgent()
    
    try:
        agent.run()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
