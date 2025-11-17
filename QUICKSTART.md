# Quick Start Guide

## ⚠️ WARNING

**FOR AUTHORIZED LAB USE ONLY**

This framework contains attack simulation code. Only use in isolated, authorized lab environments.

## 5-Minute Setup

### 1. Install Dependencies

```bash
# Ubuntu/Debian
sudo apt-get update && sudo apt-get install -y python3 python3-pip python3-venv git nmap

# Or use the automated script
sudo bash lab_setup/scripts/setup_lab.sh
```

### 2. Configure Framework

```bash
# Copy configuration template
cp config/config.example.yaml config/config.yaml

# Edit and set your lab network
nano config/config.yaml
```

**CRITICAL**: Set `allowed_networks` to match your lab:

```yaml
safety:
  allowed_networks:
    - "192.168.100.0/24"  # Your lab network here!
```

### 3. Create Lab Environment Marker

```bash
sudo touch /etc/lab_environment
```

### 4. Install Python Packages

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 5. Run Your First Scenario

```bash
# List available scenarios
python framework/core/engine.py --list

# Dry run (validate without executing)
python framework/core/engine.py --scenario scenarios/basic_recon.yaml --dry-run

# Execute (with authorization)
python framework/core/engine.py --scenario scenarios/basic_recon.yaml
```

## Quick Lab Setup (Docker)

For instant lab deployment:

```bash
cd lab_setup/docker
docker-compose up -d

# Access attacker container
docker exec -it lab-attacker /bin/bash

# Inside container
cd /attack-sim
python framework/core/engine.py --list
```

## Web Interface

```bash
# Start web UI
python framework/ui/app.py

# Open browser to: http://localhost:5000
# Login: admin / changeme (change in config!)
```

## Scenarios Overview

### Beginner
- **basic_recon.yaml** - Network scanning and enumeration

### Intermediate
- **web_app_compromise.yaml** - Web exploitation chain

### Advanced
- **ad_attack_chain.yaml** - Active Directory attacks

### Expert
- **apt_simulation.yaml** - Full APT simulation

## File Structure

```
.
├── framework/          # Core framework code
│   ├── core/          # Engine, parser, orchestrator
│   ├── modules/       # Attack modules
│   ├── utils/         # SSH, WinRM, logging
│   └── ui/            # Web interface
├── scenarios/         # Attack scenarios (YAML)
├── lab_setup/         # Lab deployment
│   ├── docker/       # Docker Compose
│   ├── vagrant/      # Vagrant VMs
│   └── scripts/      # Setup scripts
├── config/            # Configuration
├── docs/              # Documentation
├── logs/              # Execution logs
└── artifacts/         # Generated artifacts
```

## Next Steps

1. **Read Documentation**
   - [Installation Guide](docs/guides/installation.md)
   - [Usage Guide](docs/guides/usage.md)
   - [Ethical Guidelines](docs/guides/ethical_guidelines.md) ⚠️ IMPORTANT

2. **Explore Scenarios**
   - Review existing scenarios in `scenarios/`
   - Understand MITRE ATT&CK mappings
   - Learn detection strategies

3. **Run Simulations**
   - Start with beginner scenarios
   - Review generated artifacts
   - Develop detection rules

4. **Integrate with SIEM**
   - Configure SIEM output in `config.yaml`
   - Feed artifacts to your SIEM
   - Build correlation rules

## Common Commands

```bash
# List scenarios
python framework/core/engine.py --list

# List by difficulty
python framework/core/engine.py --list --difficulty beginner

# Validate scenario
python framework/core/engine.py --validate scenarios/custom.yaml

# Dry run
python framework/core/engine.py --scenario scenarios/basic_recon.yaml --dry-run

# Execute with verbose logging
python framework/core/engine.py --scenario scenarios/basic_recon.yaml --verbose

# Start web UI
python framework/ui/app.py

# Run setup script
sudo bash lab_setup/scripts/setup_lab.sh
```

## Troubleshooting

### Safety checks fail
```bash
# Edit config to include your lab network
nano config/config.yaml

# Create lab marker
sudo touch /etc/lab_environment
```

### Module import errors
```bash
# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Cannot connect to targets
```bash
# Verify target is reachable
ping 192.168.100.10

# Check if Docker lab is running
docker ps

# Check Vagrant VMs
vagrant status
```

## Safety Reminders

✅ **DO**:
- Use in isolated lab environments
- Obtain written authorization
- Review ethical guidelines
- Configure IP range restrictions
- Monitor and log all activities

❌ **DON'T**:
- Use on production systems
- Target unauthorized systems
- Disable safety mechanisms
- Share vulnerabilities publicly
- Operate without authorization

## Support

- **Documentation**: `/docs/guides/`
- **Examples**: `/scenarios/`
- **Issues**: Check logs in `/logs/`

## License

MIT License - See LICENSE file

---

**Remember: With great power comes great responsibility.**

Use this framework ethically, legally, and only in authorized environments.
