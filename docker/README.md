# Platinum Tier - Deployment Guide

## Quick Start

### Local Development
```bash
cd platinum

# Install dependencies
npm install

# Run setup
python scripts/setup.py

# Start development server
npm run dev
```

### Production with Docker
```bash
# Build and start all services
docker compose up -d

# View logs
docker compose logs -f

# Stop services
docker compose down
```

### Production with PM2
```bash
# Install PM2
npm install -g pm2

# Start all services
pm2 start ecosystem.config.js

# Save PM2 config
pm2 save

# Setup startup
pm2 startup
```

---

## Cloud Deployment

### Oracle Cloud (OCI)

1. **Create Compute Instance**
   - Shape: VM.Standard.E2.1.Micro (free tier)
   - Image: Ubuntu 22.04
   - Add SSH key

2. **Configure Security List**
   - Allow ports: 22, 3000, 8001, 8002

3. **Deploy**
```bash
ssh ubuntu@<public-ip>

# Install Docker
curl -fsSL https://get.docker.com | sh

# Clone repo
git clone <your-repo>
cd platinum

# Configure
cp .env.example .env.local
# Edit .env.local with your keys

# Start
docker compose up -d
```

### AWS EC2

1. **Launch Instance**
   - Type: t3.medium
   - AMI: Ubuntu 22.04
   - Security Group: Allow 22, 3000, 8001, 8002

2. **Deploy**
```bash
ssh ubuntu@<public-ip>

# Install dependencies
sudo apt update
sudo apt install -y docker.io docker-compose nodejs npm python3-pip
sudo usermod -aG docker $USER

# Deploy
cd /opt
git clone <your-repo>
cd platinum
docker compose up -d
```

### DigitalOcean

1. **Create Droplet**
   - Size: $12/mo (2GB RAM)
   - Image: Ubuntu 22.04

2. **Deploy**
```bash
# Same as AWS above
```

---

## Manual Installation

### Prerequisites

- Node.js 20+
- Python 3.11+
- PostgreSQL 15+ (optional)
- Redis 7+ (optional)

### Step 1: Install System Dependencies

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y nodejs npm python3 python3-pip python3-venv
sudo apt install -y postgresql redis-server

# CentOS/RHEL
sudo yum install -y nodejs python3 python3-pip
sudo yum install -y postgresql-server redis
```

### Step 2: Setup Python Environment

```bash
cd platinum
python3 -m venv .venv
source .venv/bin/activate  # Linux
.venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### Step 3: Install Node.js Dependencies

```bash
npm install
npm run build
```

### Step 4: Configure Environment

```bash
cp .env.example .env.local
# Edit .env.local with your configuration
```

### Step 5: Start Services

```bash
# Option 1: Development
npm run dev

# Option 2: Production
npm start

# Option 3: PM2
pm2 start ecosystem.config.js

# Option 4: Docker
docker compose up -d
```

---

## Odoo Integration

### Install Odoo Community

```bash
# Docker
docker run -d -p 8069:8069 \
  -e ODOO_DATABASE=odoo \
  -e ODOO_ADMIN_PASSWORD=admin \
  odoo:16.0

# Or install from source
# See: https://www.odoo.com/documentation
```

### Configure Odoo MCP

1. Create API key in Odoo:
   - Settings → Users → Your User → API Keys

2. Update `.odoo_config.json`:
```json
{
  "url": "http://localhost:8069",
  "database": "odoo",
  "username": "admin",
  "api_key": "your-api-key"
}
```

3. Start Odoo MCP:
```bash
python mcp/odoo-mcp/server.py
```

---

## Monitoring

### Health Check Endpoints

- Dashboard: `http://localhost:3000/health`
- Sync MCP: `http://localhost:8001`
- Health MCP: `http://localhost:8002`

### Log Files

```
logs/
├── cloud_agent.log
├── local_agent.log
├── cloud_sync.log
├── health_monitor.log
├── sync-mcp.log
├── health-mcp.log
└── audit_log.jsonl
```

### View Logs

```bash
# Docker
docker compose logs -f cloud-agent
docker compose logs -f local-agent

# PM2
pm2 logs platinum-cloud-agent
pm2 logs platinum-local-agent

# Direct
tail -f logs/cloud_agent.log
```

---

## Backup & Restore

### Backup Vault

```bash
# Create backup
tar -czf platinum-backup-$(date +%Y%m%d).tar.gz \
  vault/ .env.local *.json

# Upload to cloud storage
aws s3 cp platinum-backup.tar.gz s3://your-bucket/
```

### Restore from Backup

```bash
# Download backup
aws s3 cp s3://your-bucket/platinum-backup.tar.gz .

# Extract
tar -xzf platinum-backup.tar.gz -C /opt/platinum
```

### Database Backup

```bash
# PostgreSQL
pg_dump -U platinum platinum > backup.sql

# Restore
psql -U platinum platinum < backup.sql
```

---

## Troubleshooting

### Dashboard won't start

```bash
# Check Node version
node --version  # Should be 20+

# Clear cache
rm -rf node_modules .next
npm install
npm run build
```

### Python errors

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Docker issues

```bash
# Check Docker
docker --version
docker compose version

# Restart Docker
sudo systemctl restart docker

# Rebuild containers
docker compose down
docker compose build --no-cache
docker compose up -d
```

### Permission errors

```bash
# Fix ownership
sudo chown -R $USER:$USER /opt/platinum

# Fix permissions
chmod -R 755 /opt/platinum
chmod 600 /opt/platinum/.env.local
```

---

## Support

For issues and questions:
- Check logs in `logs/` directory
- Review [SECURITY.md](SECURITY.md)
- Review [SKILL.md](SKILL.md)
- Check GitHub issues

---

**Platinum Tier** v1.0.0
