# SKILL.md - Platinum Tier Agent Capabilities

## Overview
This document describes all agent capabilities, work zones, and communication protocols in the Platinum Tier system.

---

## 🤖 Agent Roster

### Cloud Agent (`cloud-agent-001`)
**Location:** Cloud VM  
**Work Zone:** Cloud-based, non-sensitive operations  
**Sync:** Full vault sync access (except protected files)

#### Capabilities

| Skill | Description | Input | Output |
|-------|-------------|-------|--------|
| `email_triage` | Categorize and prioritize emails | Email data (subject, from, body) | Task with priority, category, suggested action |
| `social_drafts` | Create social media post drafts | Platform, content, metadata | Draft task awaiting approval |
| `scheduling` | Schedule tasks for future execution | Task type, details, time | Scheduled task |
| `research` | Gather information from web/API | Query, sources | Research summary |

#### Email Triage Categories
- **Finance:** Invoices, payments, receipts → Forward to Local
- **Calendar:** Meetings, scheduling → Auto-schedule
- **General:** Regular emails → Review queue
- **Spam:** Newsletters, promos → Archive

#### Priority Rules
```python
HIGH: subject contains ['urgent', 'asap', 'critical']
NORMAL: default
LOW: subject contains ['newsletter', 'promo']
```

---

### Local Agent (`local-agent-001`)
**Location:** Local machine  
**Work Zone:** Sensitive operations requiring secrets  
**Sync:** Receives tasks from Cloud, executes locally

#### Capabilities

| Skill | Description | Input | Output |
|-------|-------------|-------|--------|
| `approve` | Approve/reject pending tasks | Task, decision, notes | Approved/rejected task |
| `whatsapp_send` | Send WhatsApp messages | Phone, message | Delivery confirmation |
| `process_payment` | Process payments | Amount, recipient, method | Payment confirmation |
| `email_send` | Send emails via SMTP | To, subject, body | Sent confirmation |
| `final_action` | Execute completed task | Task details | Completion status |

#### Auto-Approval Patterns
Tasks matching these patterns are auto-approved:
- Social drafts < 100 chars without links
- Reminder tasks
- Low-value payments (< $100) from trusted recipients

#### Payment Security
```
1. All payments require approval (unless auto-approved)
2. Amount > $1000 requires manual review
3. New recipient requires manual review
4. All payments logged to audit trail
```

---

## 🔄 A2A Communication Protocol

### Claim-by-Move Rule

When an agent wants to work on a task:
1. **Claim:** Move task file to agent's work directory
2. **Work:** Process the task
3. **Handoff:** Move to next agent's directory or Updates

### File Locations

| Location | Purpose | Access |
|----------|---------|--------|
| `vault/Signals/` | Incoming tasks | Read by Cloud |
| `vault/Cloud_Drafts/` | Cloud agent output | Read by Local |
| `vault/In_Progress/cloud/` | Cloud working | Cloud only |
| `vault/In_Progress/local/` | Local working/approvals | Local only |
| `vault/Updates/` | Completed tasks | Read-only |

### Task Lifecycle

```
┌─────────────┐
│   SIGNAL    │ Cloud Agent reads
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Cloud_Drafts│ Cloud Agent creates task
└──────┬──────┘
       │
       │ Move (A2A Handoff)
       ▼
┌─────────────┐
│In_Progress/ │ Local Agent claims
│   local/    │
└──────┬──────┘
       │
       │ Approval needed?
       ├──Yes──► Wait for approval
       │
       ▼
┌─────────────┐
│  Updates/   │ Task completed
└─────────────┘
```

---

## 📋 Task Schema

```json
{
  "id": "task-20250301120000",
  "type": "email_triage",
  "status": "pending",
  "content": {
    "email": {
      "subject": "Invoice #12345",
      "from": "vendor@example.com",
      "body": "Please find attached..."
    },
    "priority": "high",
    "category": "finance",
    "suggested_action": "forward_to_local"
  },
  "created_at": "2025-03-01T12:00:00",
  "updated_at": "2025-03-01T12:00:00",
  "assigned_to": "cloud",
  "metadata": {
    "requires_local_approval": true
  }
}
```

### Task Statuses

| Status | Description | Next Action |
|--------|-------------|-------------|
| `pending` | New task, not started | Process |
| `in_progress` | Being worked on | Complete |
| `awaiting_approval` | Waiting for Local approval | Approve/Reject |
| `approved` | Approved by Local | Execute |
| `rejected` | Rejected by Local | Archive |
| `completed` | Successfully completed | Log to Updates |
| `failed` | Execution failed | Retry/Alert |

---

## 🔌 MCP Tool Reference

### Sync MCP Tools

#### `sync_get_status`
Get current vault synchronization status.
```json
// Request
{}

// Response
{
  "sync_mode": "git",
  "last_sync": "2025-03-01T12:00:00",
  "file_counts": {
    "Cloud_Drafts": 5,
    "Signals": 2,
    "Updates": 150
  }
}
```

#### `sync_claim_file`
Claim a file for editing (A2A protocol).
```json
// Request
{
  "file_path": "In_Progress/local/task-001.json",
  "claimed_by": "local-agent-001"
}

// Response
{
  "success": true,
  "file": "In_Progress/local/task-001.json",
  "claimed_by": "local-agent-001"
}
```

### Health MCP Tools

#### `health_get_system`
Get system health metrics.
```json
// Request
{}

// Response
{
  "cpu": {"percent": 23, "status": "normal"},
  "memory": {"percent": 45, "status": "normal"},
  "disk": {"percent": 62, "status": "normal"}
}
```

#### `health_restart_service`
Request service restart.
```json
// Request
{
  "service_name": "cloud-agent"
}

// Response
{
  "success": true,
  "service": "cloud-agent",
  "message": "Restart requested"
}
```

### Odoo MCP Tools

#### `odoo_get_partners`
Get customer/partner list.
```json
// Request
{"limit": 10}

// Response
{
  "partners": [
    {"id": 1, "name": "Azure Interior", "email": "contact@azure.interior"}
  ],
  "count": 1
}
```

#### `odoo_revenue_summary`
Get revenue metrics.
```json
// Request
{}

// Response
{
  "confirmed_revenue": 1500.00,
  "pending_revenue": 2300.00,
  "currency": "USD",
  "order_count": 2
}
```

---

## 📊 Work Zone Metrics

### Cloud Agent Metrics
- Emails triaged per day
- Social drafts created
- Tasks scheduled
- Research queries processed

### Local Agent Metrics
- Tasks approved/rejected
- WhatsApp messages sent
- Payments processed
- Auto-approval rate

### System Metrics
- A2A handoff latency
- Sync success rate
- Task completion time
- Error rate

---

## 🔐 Security Boundaries

### Cloud Agent (Cannot Access)
- `.env.local` file
- Payment credentials
- WhatsApp API keys
- SMTP passwords
- Local file system

### Local Agent (Can Access)
- All vault directories
- `.env.local` (for secrets)
- Local network resources
- Payment APIs
- Communication APIs

### Sync Boundaries
**Never Synced:**
- `.env*` files
- `*.key`, `*.pem`, `*.secret`
- `credentials.json`
- `.vault_key`

**Always Synced:**
- `Cloud_Drafts/*.json`
- `Signals/*.json`
- `Updates/*.json` (except audit_log)
- `In_Progress/cloud/*.json`

---

## 🛠️ Extending Agents

### Adding a New Skill

1. **Define the skill** in the agent class:
```python
def new_skill(self, param1: str, param2: Dict) -> Task:
    """Skill description"""
    # Implementation
    task = Task(...)
    return task
```

2. **Add to capabilities** list:
```python
self.capabilities = ['existing', 'new_skill']
```

3. **Update SKILL.md** with documentation

### Adding a New Agent

1. Create agent file in `agents/new_agent/`
2. Define work zone and capabilities
3. Add to health monitor service list
4. Update A2A routing logic

---

**Version:** 1.0.0  
**Last Updated:** 2025-03-01
