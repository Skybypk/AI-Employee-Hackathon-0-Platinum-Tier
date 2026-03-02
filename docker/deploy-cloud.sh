#!/bin/bash
# Oracle Cloud / AWS Deployment Script
# Platinum Tier - Personal AI Employee
#
# Usage: ./deploy-cloud.sh [oracle|aws] [instance-name]

set -e

CLOUD_PROVIDER=${1:-oracle}
INSTANCE_NAME=${2:-platinum-ai}
REGION=${3:-us-east-1}

echo "=============================================="
echo "PLATINUM TIER - CLOUD DEPLOYMENT"
echo "=============================================="
echo "Provider: $CLOUD_PROVIDER"
echo "Instance: $INSTANCE_NAME"
echo "Region: $REGION"
echo "=============================================="

# Common setup script
COMMON_SETUP='
#!/bin/bash
set -e

echo "Setting up Platinum Tier..."

# Update system
apt update && apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
usermod -aG docker ubuntu

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Install Node.js 20
curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
apt install -y nodejs

# Install Python 3.11
apt install -y python3.11 python3.11-venv python3-pip

# Install PM2
npm install -g pm2

# Install Git
apt install -y git

# Create platinum user
useradd -m -s /bin/bash platinum || true

# Create directories
mkdir -p /opt/platinum
mkdir -p /opt/platinum/vault/Cloud_Drafts
mkdir -p /opt/platinum/vault/Signals
mkdir -p /opt/platinum/vault/Updates
mkdir -p /opt/platinum/vault/In_Progress/local
mkdir -p /opt/platinum/vault/In_Progress/cloud
mkdir -p /opt/platinum/logs

chown -R platinum:platinum /opt/platinum

echo "Base setup complete!"
'

if [ "$CLOUD_PROVIDER" = "oracle" ]; then
    echo "Generating Oracle Cloud (OCI) deployment commands..."
    
    cat << EOF
# Oracle Cloud Infrastructure (OCI) Deployment
# Run these commands to deploy to Oracle Cloud

# 1. Create compute instance
oci compute instance launch \\
  --compartment-id <YOUR_COMPARTMENT_ID> \\
  --shape VM.Standard.E2.1.Micro \\
  --image-id <UBUNTU_22_IMAGE_ID> \\
  --display-name "$INSTANCE_NAME" \\
  --availability-domain <AD> \\
  --subnet-id <SUBNET_ID> \\
  --assign-public-ip true \\
  --ssh-authorized-keys file://~/.ssh/id_rsa.pub \\
  --user-data-file <(echo "$COMMON_SETUP" | base64)

# 2. After instance is running, get the public IP
# oci compute instance get --instance-id <INSTANCE_ID>

# 3. Configure security list to allow ports
# Required ports: 22 (SSH), 3000 (Dashboard), 8001-8002 (MCP)

# 4. SSH into instance and deploy
# ssh -i ~/.ssh/id_rsa ubuntu@<PUBLIC_IP>

EOF

elif [ "$CLOUD_PROVIDER" = "aws" ]; then
    echo "Generating AWS deployment commands..."
    
    cat << EOF
# Amazon Web Services (AWS) Deployment
# Run these commands to deploy to AWS

# 1. Create security group
aws ec2 create-security-group \\
  --group-name platinum-sg \\
  --description "Security group for Platinum Tier AI" \\
  --region $REGION

# 2. Add security group rules
aws ec2 authorize-security-group-ingress \\
  --group-name platinum-sg \\
  --protocol tcp \\
  --port 22 \\
  --cidr 0.0.0.0/0 \\
  --region $REGION

aws ec2 authorize-security-group-ingress \\
  --group-name platinum-sg \\
  --protocol tcp \\
  --port 3000 \\
  --cidr 0.0.0.0/0 \\
  --region $REGION

aws ec2 authorize-security-group-ingress \\
  --group-name platinum-sg \\
  --protocol tcp \\
  --port 8001-8002 \\
  --cidr 0.0.0.0/0 \\
  --region $REGION

# 3. Launch EC2 instance
aws ec2 run-instances \\
  --image-id ami-0c55b159cbfafe1f0 \\
  --instance-type t3.medium \\
  --key-name <YOUR_KEY_PAIR> \\
  --security-groups platinum-sg \\
  --user-data file://<(echo "$COMMON_SETUP") \\
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=$INSTANCE_NAME}]' \\
  --region $REGION

# 4. Get public IP
# aws ec2 describe-instances --filters "Name=tag:Name,Values=$INSTANCE_NAME" --query 'Reservations[*].Instances[*].PublicIpAddress'

EOF

else
    echo "Unknown provider: $CLOUD_PROVIDER"
    echo "Usage: $0 [oracle|aws] [instance-name]"
    exit 1
fi

echo ""
echo "=============================================="
echo "DEPLOYMENT SCRIPTS GENERATED"
echo "=============================================="
echo ""
echo "Next steps:"
echo "1. Copy the commands above"
echo "2. Replace <PLACEHOLDERS> with your values"
echo "3. Run the commands in your cloud console"
echo "4. SSH into the instance and run:"
echo "   cd /opt/platinum"
echo "   docker compose up -d"
echo ""
