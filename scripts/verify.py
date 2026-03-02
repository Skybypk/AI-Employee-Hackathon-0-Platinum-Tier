#!/usr/bin/env python3
"""
Platinum Tier - Verification Script
Verifies all files and configurations are in place
"""

import os
import sys
from pathlib import Path

# PROJECT_ROOT is the parent of scripts directory
PROJECT_ROOT = Path(__file__).parent.parent

# Required files
REQUIRED_FILES = [
    'package.json',
    'requirements.txt',
    'README.md',
    'SECURITY.md',
    'SKILL.md',
    'ecosystem.config.js',
    'next.config.ts',
    'tsconfig.json',
    '.gitignore',
    '.env.example',
]

# Required directories
REQUIRED_DIRS = [
    'agents/cloud',
    'agents/local',
    'scripts',
    'mcp/sync-mcp',
    'mcp/health-mcp',
    'mcp/odoo-mcp',
    'vault/Cloud_Drafts',
    'vault/Signals',
    'vault/Updates',
    'vault/In_Progress/local',
    'vault/In_Progress/cloud',
    'docker',
    'src/app',
    'src/components',
    'src/lib',
    'logs',
]

# Required Python files
PYTHON_FILES = [
    'agents/cloud/agent.py',
    'agents/local/agent.py',
    'scripts/cloud_sync_watcher.py',
    'scripts/health_monitor.py',
    'scripts/setup.py',
    'scripts/start_watchers.py',
    'mcp/sync-mcp/server.py',
    'mcp/health-mcp/server.py',
    'mcp/odoo-mcp/server.py',
]

# Required Docker files
DOCKER_FILES = [
    'docker/docker-compose.yml',
    'docker/Dockerfile.dashboard',
    'docker/Dockerfile.python',
    'docker/deploy-cloud.sh',
    'docker/init.sql',
    'docker/README.md',
]

# Required Next.js files
NEXTJS_FILES = [
    'src/app/layout.tsx',
    'src/app/page.tsx',
    'src/app/dashboard/page.tsx',
    'src/app/api/health/route.ts',
    'src/app/globals.css',
    'src/lib/utils.ts',
    'src/components/ui/card.tsx',
    'src/components/ui/badge.tsx',
]


def check_file(path: Path) -> bool:
    """Check if file exists"""
    exists = path.exists()
    status = "[OK]" if exists else "[MISSING]"
    print(f"  {status} {path}")
    return exists


def main():
    """Run verification"""
    print("\n")
    print("+" + "=" * 56 + "+")
    print("|" + " " * 15 + "PLATINUM TIER VERIFICATION" + " " * 15 + "|")
    print("+" + "=" * 56 + "+")
    print()

    all_passed = True

    # Check required files
    print("Checking Required Files:")
    for file in REQUIRED_FILES:
        if not check_file(PROJECT_ROOT / file):
            all_passed = False
    print()

    # Check directories
    print("Checking Directories:")
    for dir_path in REQUIRED_DIRS:
        if not check_file(PROJECT_ROOT / dir_path):
            all_passed = False
    print()

    # Check Python files
    print("Checking Python Files:")
    for file in PYTHON_FILES:
        if not check_file(PROJECT_ROOT / file):
            all_passed = False
    print()

    # Check Docker files
    print("Checking Docker Files:")
    for file in DOCKER_FILES:
        if not check_file(PROJECT_ROOT / file):
            all_passed = False
    print()

    # Check Next.js files
    print("Checking Next.js Files:")
    for file in NEXTJS_FILES:
        if not check_file(PROJECT_ROOT / file):
            all_passed = False
    print()

    # Check Python dependencies
    print("Checking Python Dependencies:")
    try:
        import psutil
        print("  [OK] psutil installed")
    except ImportError:
        print("  [MISSING] psutil not installed (run: pip install -r requirements.txt)")
        all_passed = False

    try:
        import watchdog
        print("  [OK] watchdog installed")
    except ImportError:
        print("  [MISSING] watchdog not installed (run: pip install -r requirements.txt)")
        all_passed = False
    print()

    # Summary
    print("+" + "=" * 56 + "+")
    if all_passed:
        print("|" + " " * 18 + "ALL CHECKS PASSED!" + " " * 18 + "|")
    else:
        print("|" + " " * 15 + "SOME CHECKS FAILED" + " " * 15 + "|")
    print("+" + "=" * 56 + "+")
    print()

    if all_passed:
        print("Next steps:")
        print("  1. Copy .env.example to .env.local")
        print("  2. Edit .env.local with your API keys")
        print("  3. Run: npm install")
        print("  4. Run: npm run dev")
        print()
        print("Or use Docker:")
        print("  1. docker compose up -d")
        print()
    else:
        print("Please fix the missing files/dependencies above.")
        sys.exit(1)


if __name__ == '__main__':
    main()
