# Usage Guide

## Overview

This guide covers how to use the Attack Simulation Framework for blue team training exercises.

## Before You Begin

### Prerequisites Checklist

- [ ] Framework installed and configured
- [ ] Lab environment deployed and isolated
- [ ] `config.yaml` configured with correct IP ranges
- [ ] Authorization obtained and documented
- [ ] Ethical guidelines reviewed and understood
- [ ] Lab environment marker created (`/etc/lab_environment`)

### Safety Verification

```bash
# Verify safety configuration
python -c "
from framework.core.safety import SafetyValidator
v = SafetyValidator()
v.display_safety_banner()
"
```

## Command Line Interface (CLI)

### Basic Commands

#### List Available Scenarios

```bash
python framework/core/engine.py --list
```

Example output:
```
AVAILABLE SCENARIOS
===================

1. Basic Network Reconnaissance
   Difficulty: beginner
   Fundamental network scanning techniques
   File: scenarios/basic_recon.yaml
   MITRE: T1595.002, T1046

2. Web Application Compromise Chain
   Difficulty: intermediate
   ...
```

#### Execute a Scenario

```bash
# By file path
python framework/core/engine.py --scenario scenarios/basic_recon.yaml

# By name
python framework/core/engine.py --scenario "Basic Network Reconnaissance"
```

#### Dry Run (Validation Only)

```bash
python framework/core/engine.py --scenario scenarios/basic_recon.yaml --dry-run
```

This will:
- Load and validate the scenario
- Perform safety checks
- Show what would be executed
- NOT actually execute attacks

#### Validate Scenario File

```bash
python framework/core/engine.py --validate scenarios/custom_scenario.yaml
```

#### Filter by Difficulty

```bash
python framework/core/engine.py --list --difficulty beginner
python framework/core/engine.py --list --difficulty intermediate
python framework/core/engine.py --list --difficulty advanced
python framework/core/engine.py --list --difficulty expert
```

#### Verbose Mode

```bash
python framework/core/engine.py --scenario scenarios/basic_recon.yaml --verbose
```

#### Custom Configuration

```bash
python framework/core/engine.py --scenario scenarios/basic_recon.yaml --config /path/to/config.yaml
```

### Execution Flow

When you execute a scenario:

1. **Safety Banner** displayed
2. **Scenario Loaded** and validated
3. **Safety Checks** performed:
   - IP range validation
   - Isolation marker verification
   - User confirmation prompt
4. **Execution Begins**:
   - Each step executed in order
   - Progress displayed
   - Artifacts generated
5. **Completion**:
   - Results summary
   - Artifacts listed
   - Logs saved

### Example Execution

```bash
$ python framework/core/engine.py --scenario scenarios/basic_recon.yaml

╔═══════════════════════════════════════════════════════════════╗
║                    ⚠️  SECURITY WARNING ⚠️                     ║
║        OFFENSIVE SECURITY ATTACK SIMULATION FRAMEWORK         ║
║                  FOR AUTHORIZED LAB USE ONLY                  ║
╚═══════════════════════════════════════════════════════════════╝

Loading scenario: scenarios/basic_recon.yaml
✓ Scenario schema validation passed
✓ Found 1 target(s): ['192.168.100.10']
✓ Target 192.168.100.10 is in allowed network: 192.168.100.0/24
✓ Lab environment confirmed (1 markers)

════════════════════════════════════════════════════════════════
⚠️  ATTACK SIMULATION ABOUT TO START
════════════════════════════════════════════════════════════════
Scenario: Basic Network Reconnaissance
Targets:  192.168.100.10
════════════════════════════════════════════════════════════════

⚠️  WARNING: This will execute simulated attacks
⚠️  Ensure you have authorization for this activity
⚠️  Ensure you are in an isolated lab environment

Type 'YES I AUTHORIZE THIS' to continue: YES I AUTHORIZE THIS

✓ User authorization confirmed
✓ All safety checks passed

════════════════════════════════════════════════════════════════
Starting scenario execution: Basic Network Reconnaissance
Execution ID: exec_20240115_143022
Total steps: 3
════════════════════════════════════════════════════════════════

[Step 1] Starting: Scan target for open ports
Executing port_scan (attempt 1/1)
✓ Scan complete: 5 open ports found
[Step 1] Completed in 45.23s

[Step 2] Starting: Enumerate services and versions
Executing service_enum (attempt 1/1)
✓ Enumeration complete: 5 services found
[Step 2] Completed in 32.15s

[Step 3] Starting: Enumerate web application
Executing web_enum (attempt 1/1)
✓ Web enumeration complete
[Step 3] Completed in 12.34s

════════════════════════════════════════════════════════════════
Scenario execution completed: Basic Network Reconnaissance
Duration: 89.72 seconds
Success: 3/3
Failed: 0/3
════════════════════════════════════════════════════════════════

EXECUTION RESULTS
════════════════════════════════════════════════════════════════
Execution ID: exec_20240115_143022
Scenario:     Basic Network Reconnaissance
Status:       SUCCESS
Duration:     89.72 seconds

Step Results:
  ✓ Step 1: Scan target for open ports [success]
  ✓ Step 2: Enumerate services and versions [success]
  ✓ Step 3: Enumerate web application [success]

Generated Artifacts:
  - ./artifacts/reconnaissance/port_scan_192.168.100.10_20240115_143022.json
  - ./artifacts/reconnaissance/port_scan_192.168.100.10_20240115_143022.txt
  - ./artifacts/reconnaissance/service_enum_192.168.100.10_20240115_143025.txt
  - ./artifacts/reconnaissance/web_enum_http_192.168.100.10_20240115_143028.json
════════════════════════════════════════════════════════════════
```

## Web User Interface

### Starting the Web UI

```bash
python framework/ui/app.py
```

Default settings:
- **URL**: http://localhost:5000
- **Username**: admin
- **Password**: changeme (change in config.yaml)

### Web UI Features

#### 1. Dashboard
- Overview of available scenarios
- Active executions count
- Recent activity
- Safety status

#### 2. Scenarios Page
- Browse all scenarios
- Filter by difficulty
- View scenario details
- Execute or dry-run scenarios

#### 3. Monitor Page
- View active executions
- Real-time progress updates
- Execution status
- Step-by-step progress

#### 4. Visualization Page
- Attack path visualization
- Kill chain progression
- MITRE ATT&CK mapping
- Lateral movement graphs

### Executing via Web UI

1. Navigate to **Scenarios** page
2. Select desired scenario
3. Click **Details** to review
4. Click **Dry Run** to validate OR **Execute** to run
5. Confirm authorization
6. Monitor progress on **Monitor** page
7. View artifacts and logs when complete

## Working with Artifacts

### Artifact Locations

Artifacts are organized by attack stage:

```
artifacts/
├── reconnaissance/
│   ├── port_scan_192.168.100.10_20240115_143022.json
│   └── service_enum_192.168.100.10_20240115_143025.txt
├── initial_access/
│   ├── sqli_attempt_20240115_144030.log
│   └── reverse_shell_192.168.100.10_20240115_144045.sh
├── privilege_escalation/
├── lateral_movement/
├── persistence/
├── exfiltration/
└── cleanup/
```

### Artifact Types

1. **Logs** (`.log`, `.txt`)
   - Human-readable activity logs
   - Command execution records
   - Event timelines

2. **JSON** (`.json`)
   - Structured data
   - Scan results
   - Configuration snapshots

3. **Scripts** (`.sh`, `.ps1`)
   - Generated attack scripts
   - Payload examples
   - Persistence mechanisms

4. **Binary Simulations** (`.exe`, no extension)
   - Simulated malware
   - Exploit payloads (NOT functional)

### Analyzing Artifacts

#### Review Scan Results

```bash
# View port scan results
cat artifacts/reconnaissance/port_scan_*.json | jq '.open_ports'

# View service enumeration
cat artifacts/reconnaissance/service_enum_*.txt
```

#### Feed to SIEM

Artifacts can be ingested into your SIEM for analysis:

```bash
# Copy artifacts to SIEM input directory
cp artifacts/**/*.json /var/log/siem/input/

# Or send via syslog
logger -f artifacts/reconnaissance/port_scan_*.log -t attack_sim
```

## Logging

### Log Files

```
logs/
├── system.log      # Framework operations
├── attacks.log     # Attack execution logs
└── audit.log       # Safety and authorization audit trail
```

### Log Formats

Configure in `config.yaml`:

```yaml
logging:
  format: "json"  # json, syslog, cef, text
```

#### JSON Format

```json
{
  "timestamp": "2024-01-15T14:30:22Z",
  "level": "INFO",
  "logger": "reconnaissance",
  "message": "Port scan initiated",
  "attack_stage": "reconnaissance",
  "mitre_technique": "T1046",
  "target": "192.168.100.10",
  "execution_id": "exec_20240115_143022"
}
```

#### CEF Format

```
CEF:0|OffensiveLab|AttackSimulator|1.0|INFO|reconnaissance|3|rt=Jan 15 2024 14:30:22 msg=Port scan initiated src=192.168.100.5 dst=192.168.100.10 act=reconnaissance cs1=T1046 cs1Label=MITRETechnique
```

### SIEM Integration

Configure in `config.yaml`:

```yaml
logging:
  siem:
    enabled: true
    type: "syslog"
    host: "192.168.100.50"
    port: 514
    protocol: "udp"
```

Supported SIEM types:
- Syslog (generic)
- Splunk
- ELK Stack
- QRadar
- ArcSight

## Advanced Usage

### Creating Custom Scenarios

See [Creating Scenarios Guide](creating_scenarios.md)

### Emergency Stop

If you need to halt execution immediately:

1. **Keyboard Interrupt**: Press `Ctrl+C`
2. **Emergency Stop API** (from another terminal):

```python
from framework.core.safety import EmergencyStop
EmergencyStop.activate()
```

### Scenario Chaining

Execute multiple scenarios in sequence:

```bash
#!/bin/bash
scenarios=(
    "scenarios/basic_recon.yaml"
    "scenarios/web_app_compromise.yaml"
)

for scenario in "${scenarios[@]}"; do
    python framework/core/engine.py --scenario "$scenario"
    sleep 300  # 5-minute delay between scenarios
done
```

### Custom Module Development

Add custom attack modules:

1. Create module in `framework/modules/custom/`
2. Inherit from `AttackModule`
3. Implement `execute()` method
4. Register in `ModuleLoader`

Example:

```python
from framework.modules.module_loader import AttackModule

class CustomExploitModule(AttackModule):
    def execute(self, params):
        target = params.get('target')
        # Your attack logic here
        return {
            'success': True,
            'artifacts': []
        }
```

## Blue Team Integration

### Detection Development Workflow

1. **Execute Scenario**
   ```bash
   python framework/core/engine.py --scenario scenarios/basic_recon.yaml
   ```

2. **Collect Artifacts**
   - Review generated logs
   - Check network traffic captures
   - Examine system changes

3. **Develop Detections**
   - Write SIEM rules
   - Create IDS signatures
   - Configure EDR alerts

4. **Test Detections**
   - Re-run scenario
   - Verify alerts triggered
   - Tune for false positives

5. **Document**
   - Detection logic
   - Alert thresholds
   - Response procedures

### Example: Port Scan Detection

After running reconnaissance scenario:

```yaml
# Splunk Detection Rule
name: "Port Scan Detected"
search: |
  index=network sourcetype=firewall
  | stats dc(dest_port) as unique_ports by src_ip
  | where unique_ports > 100
  | eval severity="high"
trigger:
  condition: unique_ports > 100
  window: 5m
action:
  alert: security_team
  priority: high
```

## Troubleshooting

### Common Issues

#### Safety Checks Fail

```
Error: Target 192.168.100.10 is NOT in any allowed network
```

**Solution**: Add to `config.yaml`:
```yaml
safety:
  allowed_networks:
    - "192.168.100.0/24"
```

#### Module Not Found

```
Error: Unknown module 'custom_exploit' for stage 'initial_access'
```

**Solution**: Check module name in scenario file matches registered modules

#### Connection Timeout

```
Error: SSH connection failed: Connection timed out
```

**Solutions**:
- Verify target is running: `ping 192.168.100.10`
- Check firewall rules
- Verify SSH service running on target

## Best Practices

### 1. Start Simple
- Begin with beginner scenarios
- Understand each step
- Review artifacts thoroughly

### 2. Incremental Complexity
- Master reconnaissance before exploitation
- Understand each attack stage
- Build detection capabilities progressively

### 3. Document Everything
- Keep execution logs
- Note observations
- Document detections developed

### 4. Regular Testing
- Schedule recurring exercises
- Vary scenarios
- Test different times/days

### 5. Team Collaboration
- Run exercises with SOC team
- Discuss findings
- Share lessons learned

## Next Steps

- Review [Creating Scenarios Guide](creating_scenarios.md)
- Study existing scenarios in `scenarios/`
- Develop custom attack scenarios
- Integrate with your SIEM
- Build comprehensive detection library

## Support

For issues:
- Check logs in `logs/`
- Review scenario documentation
- Consult ethical guidelines
- Report bugs to maintainers

---

**Remember**: Always obtain proper authorization before executing any attack simulations!
