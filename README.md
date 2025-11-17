# Offensive Security Lab - Attack Simulation Framework

![Security Warning](https://img.shields.io/badge/SECURITY-LAB%20USE%20ONLY-red?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## ⚠️ CRITICAL WARNING

**THIS FRAMEWORK IS DESIGNED EXCLUSIVELY FOR AUTHORIZED SECURITY TRAINING IN ISOLATED LAB ENVIRONMENTS**

- ❌ **NEVER** use on production systems
- ❌ **NEVER** use on networks you don't own
- ❌ **NEVER** use without explicit written authorization
- ✅ **ONLY** use in isolated, controlled lab environments
- ✅ **ONLY** use for blue team training and detection development

**Unauthorized use of this framework may violate computer fraud and abuse laws. Users are solely responsible for ensuring lawful and ethical use.**

---

## Overview

The Offensive Security Lab Attack Simulation Framework is a comprehensive platform for simulating realistic attack chains in controlled environments. Designed specifically for blue team training, this framework executes scripted attacks that generate authentic artifacts for defenders to detect, analyze, and respond to.

### Key Features

- 🎯 **Realistic Attack Simulation**: Execute complete attack chains following MITRE ATT&CK framework
- 🔧 **Modular Architecture**: Plug-and-play attack modules for different techniques
- 📊 **SIEM Integration**: Export logs in multiple formats (JSON, syslog, CEF)
- 🎨 **Visual Attack Path**: Track and visualize compromise progression
- 🖥️ **Web Control Interface**: Manage scenarios, targets, and monitor progress
- 🛡️ **Safety Mechanisms**: IP range validation, isolation checks, kill switches
- 📚 **Educational Focus**: Detailed documentation with detection guidance

### Attack Chain Stages

1. **Reconnaissance**: Port scanning, service enumeration, vulnerability discovery
2. **Initial Access**: Exploitation, phishing simulation, credential attacks
3. **Privilege Escalation**: Local exploits, misconfiguration abuse
4. **Lateral Movement**: Pass-the-hash, SMB relay, remote execution
5. **Persistence**: Registry modifications, scheduled tasks, services
6. **Data Exfiltration**: Document theft, credential dumping
7. **Cleanup**: Log manipulation, artifact removal

## Quick Start

### Prerequisites

```bash
# Python 3.8 or higher
python3 --version

# Virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### Basic Setup

```bash
# 1. Clone repository
git clone <repository-url>
cd Offensive-Security-Lab-Automated-Attack-Simulation-Framework-for-Blue-Team-Training

# 2. Configure allowed IP ranges (CRITICAL)
cp config/config.example.yaml config/config.yaml
nano config/config.yaml  # Edit allowed_networks

# 3. Start control interface
python framework/ui/app.py

# 4. Access web UI
# Navigate to http://localhost:5000
```

### Running Your First Scenario

```bash
# Command-line execution
python framework/core/engine.py --scenario scenarios/basic_recon.yaml --target 192.168.100.10

# Or use the Web UI for full control
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Control Interface (Web UI)               │
│          Scenario Selection │ Monitoring │ Logging          │
└───────────────────┬─────────────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────────────┐
│                   Core Execution Engine                      │
│   Scenario Parser │ Safety Checks │ Orchestrator           │
└───────────────────┬─────────────────────────────────────────┘
                    │
        ┌───────────┼───────────┬─────────────┐
        │           │           │             │
┌───────▼──┐ ┌─────▼────┐ ┌───▼────┐  ┌────▼─────┐
│  Recon   │ │  Initial │ │ Privesc│  │ Lateral  │
│  Module  │ │  Access  │ │ Module │  │ Movement │
└──────────┘ └──────────┘ └────────┘  └──────────┘
        │           │           │             │
┌───────▼──┐ ┌─────▼────┐ ┌───▼────┐  ┌────▼─────┐
│Persistence│ │Exfiltrate│ │ Cleanup│  │  Utils   │
└──────────┘ └──────────┘ └────────┘  └──────────┘
        │           │           │             │
        └───────────┴───────────┴─────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
┌───────▼──────┐    ┌──────────▼────────┐
│ SSH Handler  │    │  WinRM Handler    │
└───────┬──────┘    └──────────┬────────┘
        │                      │
┌───────▼──────────────────────▼────────┐
│         Target Infrastructure          │
│  Lab VMs │ Containers │ Test Hosts    │
└───────────────────────────────────────┘
```

## Project Structure

```
.
├── framework/
│   ├── core/
│   │   ├── engine.py              # Main execution engine
│   │   ├── scenario_parser.py     # YAML/JSON scenario loader
│   │   ├── orchestrator.py        # Attack chain coordinator
│   │   └── safety.py              # Safety validation
│   ├── modules/
│   │   ├── reconnaissance.py      # Recon attacks
│   │   ├── initial_access.py      # Initial compromise
│   │   ├── privilege_escalation.py
│   │   ├── lateral_movement.py
│   │   ├── persistence.py
│   │   ├── exfiltration.py
│   │   └── cleanup.py
│   ├── utils/
│   │   ├── ssh_handler.py         # SSH communication
│   │   ├── winrm_handler.py       # WinRM communication
│   │   ├── logger.py              # Logging utilities
│   │   └── artifact_generator.py  # Generate attack artifacts
│   ├── ui/
│   │   ├── app.py                 # Flask web application
│   │   ├── templates/             # HTML templates
│   │   └── static/                # CSS, JS, images
│   └── scenarios/
│       ├── basic_recon.yaml
│       ├── web_app_compromise.yaml
│       ├── ad_attack_chain.yaml
│       └── apt_simulation.yaml
├── lab_setup/
│   ├── docker/
│   │   ├── docker-compose.yaml    # Container lab topology
│   │   └── Dockerfiles/
│   ├── vagrant/
│   │   └── Vagrantfile            # VM lab topology
│   └── scripts/
│       ├── setup_ad_lab.sh
│       └── configure_vulnerable_apps.sh
├── docs/
│   ├── guides/
│   │   ├── installation.md
│   │   ├── usage.md
│   │   ├── creating_scenarios.md
│   │   └── ethical_guidelines.md
│   ├── scenarios/
│   │   └── scenario_documentation/
│   └── diagrams/
├── tests/
│   └── test_*.py
├── config/
│   ├── config.yaml
│   └── config.example.yaml
├── requirements.txt
└── README.md
```

## Scenario Format

Scenarios are defined in YAML format with clear attack stages:

```yaml
name: "Web Application Compromise"
description: "SQL injection to initial access with data exfiltration"
difficulty: "intermediate"
mitre_attack:
  - T1595.002  # Active Scanning
  - T1190      # Exploit Public-Facing Application
  - T1567      # Exfiltration Over Web Service

targets:
  - hostname: "web-server"
    ip: "192.168.100.10"
    os: "linux"

steps:
  - stage: "reconnaissance"
    module: "port_scan"
    params:
      target: "192.168.100.10"
      ports: "1-1000"

  - stage: "initial_access"
    module: "sql_injection"
    params:
      url: "http://192.168.100.10/login.php"
      payload: "admin' OR '1'='1"

  - stage: "exfiltration"
    module: "data_theft"
    params:
      files: "/var/www/data/*.txt"
      c2_server: "192.168.100.5"
```

## Safety Features

- **IP Range Validation**: Only attacks allowed network ranges
- **Isolation Checks**: Verifies lab environment markers
- **Emergency Stop**: Kill switch to halt all operations
- **Audit Logging**: Complete activity logs for review
- **Confirmation Prompts**: Interactive warnings before execution

## MITRE ATT&CK Mapping

All scenarios are mapped to MITRE ATT&CK techniques:

| Scenario | Techniques | Tactics |
|----------|-----------|---------|
| Basic Recon | T1595, T1046 | Reconnaissance |
| Web Compromise | T1190, T1059 | Initial Access, Execution |
| AD Attack | T1078, T1021, T1003 | Lateral Movement, Credential Access |

## Educational Use

Each scenario includes:
- **Learning Objectives**: What defenders should learn
- **Expected Artifacts**: Logs, files, registry keys to find
- **Detection Strategies**: How to identify the attack
- **Response Recommendations**: Steps to contain and remediate

## Lab Topologies

### Small Enterprise Lab
- Domain Controller (Windows Server)
- Web Server (Linux)
- File Server (Windows)
- Workstations (Windows 10)
- Attacker Machine (Kali Linux)

### DMZ Configuration
- External Web Server
- Database Server
- Internal Application Server
- Firewall Rules

## Legal and Ethical Guidelines

### Authorization Requirements

Before using this framework:

1. ✅ Obtain written authorization from network owner
2. ✅ Document scope and boundaries
3. ✅ Ensure isolated lab environment
4. ✅ Brief all participants on activities
5. ✅ Maintain audit logs

### Prohibited Activities

- Attacking systems without authorization
- Using framework outside designated lab
- Disabling safety mechanisms
- Sharing attack outputs publicly without context

### Compliance

Users must comply with:
- Computer Fraud and Abuse Act (CFAA)
- Relevant local and national laws
- Organizational security policies
- Industry regulations (HIPAA, PCI-DSS, etc.)

## Contributing

Contributions are welcome! Please:

1. Follow coding standards
2. Include MITRE ATT&CK mappings
3. Document detection strategies
4. Test in isolated environment
5. Submit pull request

## Support

- 📖 Documentation: `/docs` directory
- 🐛 Issues: GitHub Issues
- 💬 Discussions: GitHub Discussions

## License

MIT License - See LICENSE file for details

## Acknowledgments

- MITRE ATT&CK Framework
- NIST Cybersecurity Framework
- Blue team community
- Security researchers and educators

## Disclaimer

This tool is provided for educational and authorized security testing purposes only. The authors and contributors are not responsible for misuse or damage caused by this framework. Users assume all responsibility for ensuring legal and ethical use.

---

**Remember: With great power comes great responsibility. Use this framework ethically and legally.**
