#!/usr/bin/env python3
"""
Platinum Tier - Setup Script
Auto-installs dependencies and initializes the system
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
VAULT_ROOT = PROJECT_ROOT / 'vault'
LOGS_DIR = PROJECT_ROOT / 'logs'

# Vault directories to create
VAULT_DIRS = [
    'Cloud_Drafts',
    'Signals',
    'Updates',
    'In_Progress/local',
    'In_Progress/cloud'
]

# Configuration files to create
CONFIG_FILES = {
    '.sync_config.json': {
        'sync_mode': 'git',
        'last_sync': None,
        'files': {}
    },
    '.health_config.json': {
        'services': {},
        'system': {},
        'last_check': None,
        'restart_count': {},
        'alerts': []
    },
    '.odoo_config.json': {
        'url': 'http://localhost:8069',
        'database': 'odoo',
        'username': 'admin',
        'api_key': '',
        'timeout': 30
    }
}

# Environment template
ENV_TEMPLATE = """# Platinum Tier - Environment Configuration
# IMPORTANT: This file should NEVER be synced to cloud storage

# Database
POSTGRES_PASSWORD=platinum_secure_password_change_me

# API Keys (Add your own)
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

# Odoo Configuration
ODOO_URL=http://localhost:8069
ODOO_DATABASE=odoo
ODOO_USERNAME=admin
ODOO_API_KEY=

# WhatsApp Business API (Optional)
WHATSAPP_API_KEY=
WHATSAPP_PHONE_ID=

# Payment Processing (Optional)
STRIPE_SECRET_KEY=
PAYPAL_CLIENT_SECRET=

# Email SMTP (Optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=

# Encryption
VAULT_ENCRYPTION_KEY=
"""


def print_header(text: str):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def create_directories():
    """Create required directories"""
    print_header("Creating Directories")
    
    # Vault directories
    for dir_name in VAULT_DIRS:
        dir_path = VAULT_ROOT / dir_name
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"  ✓ Created: {dir_path}")
    
    # Logs directory
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"  ✓ Created: {LOGS_DIR}")
    
    # .gitkeep files
    for dir_name in VAULT_DIRS:
        gitkeep = VAULT_ROOT / dir_name / '.gitkeep'
        gitkeep.touch(exist_ok=True)


def create_config_files():
    """Create configuration files"""
    print_header("Creating Configuration Files")
    
    for filename, content in CONFIG_FILES.items():
        file_path = PROJECT_ROOT / filename
        if not file_path.exists():
            with open(file_path, 'w') as f:
                json.dump(content, f, indent=2)
            print(f"  ✓ Created: {file_path}")
        else:
            print(f"  - Exists: {file_path}")


def create_env_file():
    """Create environment file from template"""
    print_header("Environment Configuration")
    
    env_file = PROJECT_ROOT / '.env.local'
    if not env_file.exists():
        with open(env_file, 'w') as f:
            f.write(ENV_TEMPLATE)
        print(f"  ✓ Created: {env_file}")
        print("  ⚠ Please edit this file with your API keys")
    else:
        print(f"  - Exists: {env_file}")


def install_python_deps():
    """Install Python dependencies"""
    print_header("Installing Python Dependencies")
    
    requirements = PROJECT_ROOT / 'requirements.txt'
    if requirements.exists():
        try:
            subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '-r', str(requirements)],
                check=True,
                capture_output=True,
                text=True
            )
            print("  ✓ Python dependencies installed")
        except subprocess.CalledProcessError as e:
            print(f"  ✗ Error installing dependencies: {e}")
            return False
    else:
        print("  - requirements.txt not found")
    return True


def check_node():
    """Check Node.js installation"""
    print_header("Checking Node.js")
    
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        print(f"  ✓ Node.js: {result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print("  ✗ Node.js not found - please install Node.js 20+")
        return False


def create_demo_signal():
    """Create demo signal file"""
    print_header("Creating Demo Signal")
    
    signals_dir = VAULT_ROOT / 'Signals'
    demo_signal = {
        'id': f"demo-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        'type': 'email',
        'content': {
            'subject': 'Welcome to Platinum Tier',
            'from': 'demo@platinum.ai',
            'body': 'This is a demo email to test the system.'
        },
        'created_at': datetime.now().isoformat()
    }
    
    signal_file = signals_dir / f"{demo_signal['id']}.json"
    with open(signal_file, 'w') as f:
        json.dump(demo_signal, f, indent=2)
    
    print(f"  ✓ Created demo signal: {signal_file}")


def update_gitignore():
    """Ensure .gitignore has proper entries"""
    print_header("Updating .gitignore")
    
    gitignore = PROJECT_ROOT / '.gitignore'
    protected = [
        '.env*',
        '*.key',
        '*.pem',
        '*.secret',
        'credentials.json',
        '.vault_key',
        'node_modules/',
        '.next/',
        '__pycache__/',
        '*.pyc',
        'logs/*.log'
    ]
    
    if gitignore.exists():
        with open(gitignore, 'r') as f:
            content = f.read()
        
        missing = [p for p in protected if p not in content]
        if missing:
            with open(gitignore, 'a') as f:
                f.write('\n# Platinum Tier protected files\n')
                for pattern in missing:
                    f.write(f'{pattern}\n')
            print(f"  ✓ Added {len(missing)} patterns to .gitignore")
        else:
            print("  - .gitignore is up to date")
    else:
        with open(gitignore, 'w') as f:
            f.write('\n'.join(protected))
        print("  ✓ Created .gitignore")


def main():
    """Main setup function"""
    print("\n")
    print("+" + "=" * 58 + "+")
    print("|" + " " * 10 + "PLATINUM TIER SETUP" + " " * 27 + "|")
    print("|" + " " * 5 + "Personal AI Employee System" + " " * 24 + "|")
    print("+" + "=" * 58 + "+")
    
    # Run setup steps
    create_directories()
    create_config_files()
    create_env_file()
    
    if not install_python_deps():
        print("\n⚠ Python dependencies failed - continuing anyway")
    
    check_node()
    update_gitignore()
    create_demo_signal()
    
    # Summary
    print_header("Setup Complete!")
    print("""
Next steps:
  1. Edit .env.local with your API keys
  2. Run 'npm install' to install Node.js dependencies
  3. Run 'npm run dev' to start the dashboard
  4. Run 'docker compose up -d' for full deployment

Documentation:
  - README.md - Architecture and usage
  - SECURITY.md - Security best practices
  - SKILL.md - Agent capabilities

Support: Check README.md for troubleshooting
    """)


if __name__ == '__main__':
    main()
