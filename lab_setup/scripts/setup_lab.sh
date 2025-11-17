#!/bin/bash

# Attack Simulation Framework - Lab Setup Script
# Sets up a complete lab environment for blue team training

set -e

echo "=================================="
echo "Attack Simulation Framework"
echo "Lab Environment Setup"
echo "=================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}This script must be run as root${NC}"
   exit 1
fi

echo -e "${GREEN}[+] Installing dependencies...${NC}"

# Detect OS
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
else
    echo -e "${RED}Cannot detect OS${NC}"
    exit 1
fi

# Install dependencies based on OS
if [ "$OS" = "ubuntu" ] || [ "$OS" = "debian" ]; then
    apt-get update
    apt-get install -y \
        python3 \
        python3-pip \
        python3-venv \
        git \
        nmap \
        openssh-server \
        docker.io \
        docker-compose
elif [ "$OS" = "centos" ] || [ "$OS" = "rhel" ] || [ "$OS" = "fedora" ]; then
    yum install -y \
        python3 \
        python3-pip \
        git \
        nmap \
        openssh-server \
        docker \
        docker-compose
else
    echo -e "${YELLOW}[!] Unknown OS: $OS${NC}"
    echo -e "${YELLOW}[!] Please install dependencies manually${NC}"
fi

echo -e "${GREEN}[+] Setting up Python virtual environment...${NC}"
python3 -m venv /opt/attack-sim-env
source /opt/attack-sim-env/bin/activate

echo -e "${GREEN}[+] Installing Python packages...${NC}"
pip install --upgrade pip
pip install -r requirements.txt

echo -e "${GREEN}[+] Creating configuration files...${NC}"
if [ ! -f config/config.yaml ]; then
    cp config/config.example.yaml config/config.yaml
    echo -e "${YELLOW}[!] Please edit config/config.yaml to match your lab network${NC}"
fi

echo -e "${GREEN}[+] Creating lab environment marker...${NC}"
touch /etc/lab_environment
echo "This system is part of an attack simulation lab" > /etc/lab_environment
echo "Created: $(date)" >> /etc/lab_environment

echo -e "${GREEN}[+] Setting up log directories...${NC}"
mkdir -p logs artifacts/reconnaissance artifacts/initial_access artifacts/privilege_escalation
mkdir -p artifacts/lateral_movement artifacts/persistence artifacts/exfiltration artifacts/cleanup

echo -e "${GREEN}[+] Setting permissions...${NC}"
chmod +x framework/core/engine.py
chmod +x framework/ui/app.py

echo -e "${GREEN}[+] Testing installation...${NC}"
python3 framework/core/engine.py --list

echo ""
echo -e "${GREEN}=================================="
echo "Setup Complete!"
echo "==================================${NC}"
echo ""
echo "Next steps:"
echo "1. Edit config/config.yaml to configure allowed IP ranges"
echo "2. Start the web UI: python framework/ui/app.py"
echo "3. Or run CLI: python framework/core/engine.py --scenario scenarios/basic_recon.yaml"
echo ""
echo -e "${YELLOW}⚠️  REMEMBER: Only use in authorized lab environments!${NC}"
echo ""
