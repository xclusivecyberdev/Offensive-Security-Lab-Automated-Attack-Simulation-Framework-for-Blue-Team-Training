# Installation Guide

## Overview

This guide covers the installation and setup of the Attack Simulation Framework for blue team training environments.

## ⚠️ CRITICAL WARNINGS

- **ONLY** install in isolated lab environments
- **NEVER** install on production systems
- Ensure you have proper authorization
- This framework contains attack simulation code

## Prerequisites

### System Requirements

- **Operating System**: Linux (Ubuntu 20.04+, Debian 11+, Kali Linux) or macOS
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB, Recommended 8GB+
- **Disk Space**: 10GB+ for logs and artifacts
- **Network**: Isolated lab network (192.168.x.x, 10.x.x.x, 172.16.x.x)

### Required Software

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    nmap \
    openssh-client \
    build-essential

# RHEL/CentOS/Fedora
sudo yum install -y \
    python3 \
    python3-pip \
    git \
    nmap \
    openssh-clients \
    gcc

# macOS (using Homebrew)
brew install python3 nmap git
```

## Installation Methods

### Method 1: Quick Setup Script (Recommended)

```bash
# Clone repository
git clone https://github.com/your-org/attack-simulation-framework.git
cd attack-simulation-framework

# Run setup script
sudo bash lab_setup/scripts/setup_lab.sh
```

### Method 2: Manual Installation

#### Step 1: Clone Repository

```bash
git clone https://github.com/your-org/attack-simulation-framework.git
cd attack-simulation-framework
```

#### Step 2: Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate  # Windows
```

#### Step 3: Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### Step 4: Create Lab Environment Marker

```bash
# This marks the system as a lab environment
sudo touch /etc/lab_environment
```

#### Step 5: Configure Framework

```bash
# Copy example configuration
cp config/config.example.yaml config/config.yaml

# Edit configuration (CRITICAL: Set allowed IP ranges!)
nano config/config.yaml
```

**IMPORTANT**: You MUST edit `config.yaml` and set:
- `allowed_networks`: Your lab network ranges
- `blocked_networks`: Networks to explicitly block
- `web_ui.auth.password`: Change default password

Example configuration:

```yaml
safety:
  allowed_networks:
    - "192.168.100.0/24"  # Your lab network
  blocked_networks:
    - "0.0.0.0/0"  # Block everything else
```

#### Step 6: Create Required Directories

```bash
mkdir -p logs artifacts scenarios reports
mkdir -p artifacts/{reconnaissance,initial_access,privilege_escalation}
mkdir -p artifacts/{lateral_movement,persistence,exfiltration,cleanup}
```

#### Step 7: Set Permissions

```bash
chmod +x framework/core/engine.py
chmod +x framework/ui/app.py
chmod +x lab_setup/scripts/*.sh
```

### Method 3: Docker Installation

```bash
# Navigate to Docker configuration
cd lab_setup/docker

# Start lab environment
docker-compose up -d

# Access attacker container
docker exec -it lab-attacker /bin/bash

# Inside container
cd /attack-sim
python framework/core/engine.py --list
```

### Method 4: Vagrant Installation

```bash
# Navigate to Vagrant configuration
cd lab_setup/vagrant

# Start VMs
vagrant up

# SSH into attacker machine
vagrant ssh attacker

# Navigate to framework
cd /vagrant
python framework/core/engine.py --list
```

## Post-Installation Verification

### Verify Installation

```bash
# Activate virtual environment
source venv/bin/activate

# Test framework
python framework/core/engine.py --list

# Validate safety mechanisms
python framework/core/safety.py

# Check module loading
python framework/modules/module_loader.py
```

Expected output:
```
Available Modules:
====================

RECONNAISSANCE:
  - port_scan
  - service_enum
  - vuln_scan
  - web_enum
...
```

### Verify Configuration

```bash
# Test IP validation
python -c "
from framework.core.safety import SafetyValidator
validator = SafetyValidator()
print('Testing 192.168.100.10:', validator.validate_target_ip('192.168.100.10'))
print('Testing 8.8.8.8:', validator.validate_target_ip('8.8.8.8'))
"
```

Should show:
- Lab IP (192.168.100.10): ✓ ALLOWED
- External IP (8.8.8.8): ❌ BLOCKED

## Lab Environment Setup

### Option 1: Docker Lab (Easiest)

```bash
cd lab_setup/docker
docker-compose up -d

# Verify all containers are running
docker ps

# You should see:
# - lab-attacker
# - lab-web-server
# - lab-workstation-linux
# - lab-file-server
# - lab-siem
```

### Option 2: Vagrant Lab

```bash
cd lab_setup/vagrant
vagrant up attacker web-server file-server siem

# Check status
vagrant status

# SSH to machines
vagrant ssh attacker
```

### Option 3: Manual Lab Setup

Set up VMs manually with these network configurations:

| Machine | IP | OS | Purpose |
|---------|----|----|---------|
| Attacker | 192.168.100.5 | Kali Linux | Framework host |
| Web Server | 192.168.100.10 | Ubuntu | Vulnerable web app |
| Workstation | 192.168.100.20 | Ubuntu/Windows | User workstation |
| File Server | 192.168.100.30 | Ubuntu | File storage |
| SIEM | 192.168.100.50 | Ubuntu | Log collection |

## Starting the Framework

### CLI Mode

```bash
# Activate virtual environment
source venv/bin/activate

# List scenarios
python framework/core/engine.py --list

# Run scenario
python framework/core/engine.py --scenario scenarios/basic_recon.yaml
```

### Web UI Mode

```bash
# Start web interface
python framework/ui/app.py

# Access at: http://localhost:5000
# Default login: admin / changeme
```

## Troubleshooting

### Common Issues

#### Issue: "Module 'nmap' not found"

```bash
pip install python-nmap
```

#### Issue: "Permission denied" when running scripts

```bash
chmod +x framework/core/engine.py
chmod +x framework/ui/app.py
```

#### Issue: "Config file not found"

```bash
cp config/config.example.yaml config/config.yaml
```

#### Issue: Safety checks fail

Edit `config/config.yaml` and ensure:
1. Your lab network is in `allowed_networks`
2. External networks are in `blocked_networks`
3. Lab marker file exists: `sudo touch /etc/lab_environment`

#### Issue: Cannot connect to targets

1. Verify targets are running: `ping 192.168.100.10`
2. Check firewall rules: `sudo iptables -L`
3. Verify network configuration: `ip addr show`

### Logs and Debugging

Enable verbose logging:

```bash
python framework/core/engine.py --scenario scenarios/basic_recon.yaml --verbose
```

Check logs:

```bash
tail -f logs/system.log
tail -f logs/attacks.log
tail -f logs/audit.log
```

## Updating the Framework

```bash
# Pull latest changes
git pull origin main

# Update dependencies
source venv/bin/activate
pip install --upgrade -r requirements.txt

# Update configuration if needed
diff config/config.yaml config/config.example.yaml
```

## Uninstallation

### Remove Framework Files

```bash
# Deactivate virtual environment
deactivate

# Remove framework
cd ..
rm -rf attack-simulation-framework
```

### Remove Docker Lab

```bash
cd lab_setup/docker
docker-compose down -v
```

### Remove Vagrant Lab

```bash
cd lab_setup/vagrant
vagrant destroy -f
```

### Remove Lab Marker

```bash
sudo rm /etc/lab_environment
```

## Security Considerations

1. **Network Isolation**: Ensure lab network is completely isolated from production
2. **Firewall Rules**: Implement strict firewall rules to prevent accidental external access
3. **Access Control**: Limit who can access the framework
4. **Audit Logging**: Regularly review audit logs
5. **Version Control**: Keep framework updated with security patches

## Next Steps

After installation:

1. Read [Usage Guide](usage.md)
2. Review [Ethical Guidelines](ethical_guidelines.md)
3. Understand [Creating Scenarios](creating_scenarios.md)
4. Try the basic reconnaissance scenario
5. Review generated artifacts and logs

## Support

For issues:
- Check troubleshooting section above
- Review logs in `logs/` directory
- Consult scenario documentation
- Check GitHub issues

## License

See LICENSE file for details.
