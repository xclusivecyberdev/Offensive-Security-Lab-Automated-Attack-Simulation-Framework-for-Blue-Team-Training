"""
Persistence Modules
MITRE ATT&CK: T1053 (Scheduled Task/Job), T1547 (Boot or Logon Autostart Execution)
"""

import logging
from typing import Dict, Any
from pathlib import Path
from datetime import datetime

from framework.modules.module_loader import AttackModule

logger = logging.getLogger(__name__)


class RegistryRunModule(AttackModule):
    """
    Registry Run key persistence
    MITRE ATT&CK: T1547.001 - Registry Run Keys / Startup Folder
    """

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create registry persistence"""
        target = params.get('target')
        key_name = params.get('key_name', 'WindowsUpdate')
        payload_path = params.get('payload_path', 'C:\\Windows\\Temp\\update.exe')

        self.logger.info(f"Creating registry persistence on {target}")

        artifacts = self._generate_artifacts(target, key_name, payload_path)

        return {
            'success': True,
            'registry_key': f'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run\\{key_name}',
            'artifacts': artifacts
        }

    def _generate_artifacts(self, target: str, key_name: str, payload_path: str) -> list:
        """Generate registry persistence artifacts"""
        artifacts_dir = Path('./artifacts/persistence')
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Registry change log
        log_file = artifacts_dir / f'registry_persistence_{timestamp}.log'
        with open(log_file, 'w') as f:
            f.write(f"Registry Persistence Created\n")
            f.write(f"Target: {target}\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write(f"Key: HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run\n")
            f.write(f"Value Name: {key_name}\n")
            f.write(f"Value Data: {payload_path}\n")
            f.write(f"\nRegistry Export (simulated):\n")
            f.write(f'[HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Run]\n')
            f.write(f'"{key_name}"="{payload_path}"\n')

        # Payload file (simulated)
        payload_file = artifacts_dir / f'payload_{key_name}_{timestamp}.exe'
        with open(payload_file, 'w') as f:
            f.write(f"# Simulated malicious payload\n")
            f.write(f"# Would be executed at user logon\n")

        return [str(log_file), str(payload_file)]


class ScheduledTaskModule(AttackModule):
    """
    Scheduled Task persistence
    MITRE ATT&CK: T1053.005 - Scheduled Task
    """

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create scheduled task"""
        target = params.get('target')
        task_name = params.get('task_name', 'SystemMaintenance')
        command = params.get('command', 'C:\\Windows\\Temp\\update.exe')
        trigger = params.get('trigger', 'DAILY')

        self.logger.info(f"Creating scheduled task on {target}")

        artifacts = self._generate_artifacts(target, task_name, command, trigger)

        return {
            'success': True,
            'task_name': task_name,
            'artifacts': artifacts
        }

    def _generate_artifacts(self, target: str, task_name: str, command: str, trigger: str) -> list:
        """Generate scheduled task artifacts"""
        artifacts_dir = Path('./artifacts/persistence')
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Task XML (simulated)
        xml_file = artifacts_dir / f'scheduled_task_{task_name}_{timestamp}.xml'
        with open(xml_file, 'w') as f:
            f.write(f'''<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Date>{datetime.now().isoformat()}</Date>
    <Author>{target}\\Administrator</Author>
    <Description>System maintenance task</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>{datetime.now().isoformat()}</StartBoundary>
      <ScheduleByDay>
        <DaysInterval>1</DaysInterval>
      </ScheduleByDay>
    </CalendarTrigger>
  </Triggers>
  <Actions Context="Author">
    <Exec>
      <Command>{command}</Command>
    </Exec>
  </Actions>
</Task>''')

        # Event log entry
        log_file = artifacts_dir / f'task_creation_{timestamp}.log'
        with open(log_file, 'w') as f:
            f.write(f"Scheduled Task Created\n")
            f.write(f"Task Name: {task_name}\n")
            f.write(f"Command: {command}\n")
            f.write(f"Trigger: {trigger}\n")
            f.write(f"\nEvent ID: 4698 - A scheduled task was created\n")

        return [str(xml_file), str(log_file)]


class ServiceCreateModule(AttackModule):
    """
    Windows Service persistence
    MITRE ATT&CK: T1543.003 - Create or Modify System Process: Windows Service
    """

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create malicious service"""
        target = params.get('target')
        service_name = params.get('service_name', 'WindowsUpdater')
        binary_path = params.get('binary_path', 'C:\\Windows\\Temp\\svc.exe')

        self.logger.info(f"Creating service persistence on {target}")

        artifacts = self._generate_artifacts(target, service_name, binary_path)

        return {
            'success': True,
            'service_name': service_name,
            'artifacts': artifacts
        }

    def _generate_artifacts(self, target: str, service_name: str, binary_path: str) -> list:
        """Generate service creation artifacts"""
        artifacts_dir = Path('./artifacts/persistence')
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        log_file = artifacts_dir / f'service_creation_{timestamp}.log'
        with open(log_file, 'w') as f:
            f.write(f"Windows Service Created\n")
            f.write(f"Service Name: {service_name}\n")
            f.write(f"Binary Path: {binary_path}\n")
            f.write(f"Start Type: AUTO_START\n")
            f.write(f"\nCommand executed:\n")
            f.write(f"sc create {service_name} binPath= {binary_path} start= auto\n")
            f.write(f"\nEvent ID: 7045 - A service was installed in the system\n")

        return [str(log_file)]


class CronJobModule(AttackModule):
    """
    Cron job persistence (Linux)
    MITRE ATT&CK: T1053.003 - Cron
    """

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create cron job persistence"""
        target = params.get('target')
        schedule = params.get('schedule', '*/5 * * * *')
        command = params.get('command', '/tmp/backdoor.sh')

        self.logger.info(f"Creating cron job on {target}")

        artifacts = self._generate_artifacts(target, schedule, command)

        return {
            'success': True,
            'schedule': schedule,
            'artifacts': artifacts
        }

    def _generate_artifacts(self, target: str, schedule: str, command: str) -> list:
        """Generate cron job artifacts"""
        artifacts_dir = Path('./artifacts/persistence')
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Crontab file
        crontab_file = artifacts_dir / f'crontab_{target}_{timestamp}.txt'
        with open(crontab_file, 'w') as f:
            f.write(f"# Crontab for persistence\n")
            f.write(f"# Created: {datetime.now().isoformat()}\n")
            f.write(f"{schedule} {command}\n")

        # Syslog entry
        log_file = artifacts_dir / f'cron_persistence_{timestamp}.log'
        with open(log_file, 'w') as f:
            f.write(f"Cron Job Created\n")
            f.write(f"Target: {target}\n")
            f.write(f"Schedule: {schedule}\n")
            f.write(f"Command: {command}\n")
            f.write(f"\nSyslog entry:\n")
            f.write(f"CRON[12345]: (root) CMD ({command})\n")

        return [str(crontab_file), str(log_file)]
