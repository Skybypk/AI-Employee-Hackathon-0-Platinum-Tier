# Platinum Tier - Security Guide

## Overview
This guide covers security best practices for the Platinum Tier Personal AI Employee system.

## 🔐 Core Security Principles

### 1. Secrets Management
**CRITICAL**: Secrets are NEVER synced to cloud storage.

#### Local Secrets (.env.local)
```bash
# .env.local - NEVER commit or sync this file
# Add to .gitignore and exclude from vault sync

# Database
POSTGRES_PASSWORD=your_secure_password_here

# API Keys (Local Only)
OPENAI_API_KEY=sk-....
ANTHROPIC_API_KEY=sk-ant-....

# WhatsApp Business API
WHATSAPP_API_KEY=...
WHATSAPP_PHONE_ID=...

# Payment Processing
STRIPE_SECRET_KEY=sk_live_...
PAYPAL_CLIENT_SECRET=...

# Email (SMTP)
SMTP_PASSWORD=...

# Encryption
VAULT_ENCRYPTION_KEY=your_32_char_key_here
```

#### Protected Files (Never Synced)
The following patterns are blocked from vault sync:
- `.env*` - Environment files
- `*.key` - Private keys
- `*.pem` - Certificate files
- `*.secret` - Secret files
- `credentials.json` - Service account credentials
- `.gitignore` - Git configuration

### 2. Encryption at Rest

#### Vault Encryption Setup
```bash
# Generate encryption key
openssl rand -base64 32 > .vault_key

# Encrypt vault files (example using age)
age -o vault/Cloud_Drafts/data.json.age -R .vault_key vault/Cloud_Drafts/data.json

# Decrypt when needed
age -d -i .vault_key vault/Cloud_Drafts/data.json.age > vault/Cloud_Drafts/data.json
```

#### File-Level Encryption (Python)
```python
from cryptography.fernet import Fernet

# Generate key (store securely, never in code)
key = Fernet.generate_key()
cipher = Fernet(key)

# Encrypt
encrypted = cipher.encrypt(b"sensitive data")

# Decrypt
decrypted = cipher.decrypt(encrypted)
```

### 3. Network Security

#### Firewall Rules (Production)
```bash
# Allow only necessary ports
sudo ufw default deny incoming
sudo ufw allow 22/tcp        # SSH (restrict to known IPs)
sudo ufw allow 3000/tcp      # Dashboard (HTTPS via reverse proxy)
sudo ufw allow 443/tcp       # HTTPS
sudo ufw enable
```

#### Docker Network Isolation
```yaml
# docker-compose.yml
networks:
  platinum-network:
    driver: bridge
    ipam:
      config:
        - subnet: 172.28.0.0/16
```

### 4. Access Control

#### User Permissions (Linux)
```bash
# Create dedicated user
sudo useradd -r -s /bin/false platinum

# Set file permissions
sudo chown -R platinum:platinum /opt/platinum
sudo chmod -R 750 /opt/platinum

# Restrict sensitive files
chmod 600 /opt/platinum/.env.local
chmod 600 /opt/platinum/.vault_key
```

#### API Authentication
All MCP servers should implement authentication:
```python
# Example: Token-based auth
import os
from functools import wraps

API_TOKEN = os.environ.get('MCP_API_TOKEN')

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if token != f'Bearer {API_TOKEN}':
            return {'error': 'Unauthorized'}, 401
        return f(*args, **kwargs)
    return decorated
```

### 5. Audit Trail

All actions are logged to `vault/Updates/audit_log.jsonl`:
```json
{
  "timestamp": "2025-03-01T12:30:00",
  "agent": "local-agent-001",
  "action": "PAYMENT",
  "task_id": "payment-20250301121500",
  "result": "Processed $500.00 to vendor@example.com"
}
```

#### Log Retention
```bash
# Rotate logs weekly
sudo logrotate /etc/logrotate.d/platinum

# Keep 90 days of audit logs
find /opt/platinum/logs -name "*.log" -mtime +90 -delete
```

### 6. Security Checklist

#### Before Deployment
- [ ] Generate unique encryption keys
- [ ] Set strong database passwords
- [ ] Configure firewall rules
- [ ] Enable HTTPS/TLS
- [ ] Set up log rotation
- [ ] Configure backup encryption
- [ ] Review and restrict API access
- [ ] Enable 2FA for cloud accounts

#### Regular Maintenance
- [ ] Review audit logs weekly
- [ ] Update dependencies monthly
- [ ] Rotate API keys quarterly
- [ ] Test backup restoration
- [ ] Review access permissions
- [ ] Scan for vulnerabilities

### 7. Incident Response

#### If Compromised
1. Immediately stop all services: `docker compose down`
2. Rotate all API keys and passwords
3. Review audit logs for suspicious activity
4. Check for unauthorized file changes
5. Restore from known-good backup
6. Update security configurations
7. Document incident and response

#### Contact
Security issues: security@yourcompany.com

---

**Remember**: Security is ongoing. Regularly review and update these practices.
