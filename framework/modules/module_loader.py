"""
Module Loader - Dynamically load and manage attack modules
"""

import logging
import importlib
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class AttackModule:
    """Base class for all attack modules"""

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize attack module

        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.logger = logging.getLogger(self.__class__.__name__)

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute attack module

        Args:
            params: Execution parameters

        Returns:
            Result dictionary with success status and artifacts
        """
        raise NotImplementedError("Subclasses must implement execute()")

    def validate_params(self, params: Dict[str, Any]) -> bool:
        """
        Validate execution parameters

        Args:
            params: Parameters to validate

        Returns:
            True if valid, False otherwise
        """
        return True


class ModuleLoader:
    """
    Load and manage attack modules
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize module loader

        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.modules = {}  # Cache loaded modules
        self.module_registry = self._build_module_registry()

    def _build_module_registry(self) -> Dict[str, Dict[str, str]]:
        """
        Build registry of available modules

        Returns:
            Dictionary mapping stage -> module -> class path
        """
        return {
            'reconnaissance': {
                'port_scan': 'framework.modules.reconnaissance.PortScanModule',
                'service_enum': 'framework.modules.reconnaissance.ServiceEnumModule',
                'vuln_scan': 'framework.modules.reconnaissance.VulnScanModule',
                'web_enum': 'framework.modules.reconnaissance.WebEnumModule',
            },
            'initial_access': {
                'sql_injection': 'framework.modules.initial_access.SQLInjectionModule',
                'reverse_shell': 'framework.modules.initial_access.ReverseShellModule',
                'web_exploit': 'framework.modules.initial_access.WebExploitModule',
                'credential_spray': 'framework.modules.initial_access.CredentialSprayModule',
            },
            'privilege_escalation': {
                'sudo_exploit': 'framework.modules.privilege_escalation.SudoExploitModule',
                'kernel_exploit': 'framework.modules.privilege_escalation.KernelExploitModule',
                'misconfiguration': 'framework.modules.privilege_escalation.MisconfigModule',
            },
            'lateral_movement': {
                'pass_the_hash': 'framework.modules.lateral_movement.PassTheHashModule',
                'smb_relay': 'framework.modules.lateral_movement.SMBRelayModule',
                'rdp_hijack': 'framework.modules.lateral_movement.RDPHijackModule',
                'ssh_lateral': 'framework.modules.lateral_movement.SSHLateralModule',
            },
            'persistence': {
                'registry_run': 'framework.modules.persistence.RegistryRunModule',
                'scheduled_task': 'framework.modules.persistence.ScheduledTaskModule',
                'service_create': 'framework.modules.persistence.ServiceCreateModule',
                'cron_job': 'framework.modules.persistence.CronJobModule',
            },
            'exfiltration': {
                'data_theft': 'framework.modules.exfiltration.DataTheftModule',
                'credential_dump': 'framework.modules.exfiltration.CredentialDumpModule',
                'screenshot': 'framework.modules.exfiltration.ScreenshotModule',
            },
            'cleanup': {
                'log_clear': 'framework.modules.cleanup.LogClearModule',
                'artifact_remove': 'framework.modules.cleanup.ArtifactRemoveModule',
                'process_kill': 'framework.modules.cleanup.ProcessKillModule',
            }
        }

    def get_module(self, stage: str, module_name: str) -> Optional[AttackModule]:
        """
        Get attack module instance

        Args:
            stage: Attack stage
            module_name: Module name

        Returns:
            AttackModule instance or None
        """
        cache_key = f"{stage}.{module_name}"

        # Return cached module if available
        if cache_key in self.modules:
            return self.modules[cache_key]

        # Load module
        try:
            if stage not in self.module_registry:
                logger.error(f"Unknown attack stage: {stage}")
                return None

            if module_name not in self.module_registry[stage]:
                logger.error(f"Unknown module '{module_name}' for stage '{stage}'")
                logger.info(f"Available modules: {list(self.module_registry[stage].keys())}")
                return None

            module_path = self.module_registry[stage][module_name]
            module_class = self._import_module_class(module_path)

            if module_class:
                instance = module_class(self.config)
                self.modules[cache_key] = instance
                logger.info(f"✓ Loaded module: {stage}/{module_name}")
                return instance

        except Exception as e:
            logger.error(f"Failed to load module {stage}/{module_name}: {e}", exc_info=True)

        return None

    def _import_module_class(self, module_path: str):
        """
        Dynamically import module class

        Args:
            module_path: Full module class path

        Returns:
            Module class or None
        """
        try:
            parts = module_path.rsplit('.', 1)
            module_name = parts[0]
            class_name = parts[1]

            module = importlib.import_module(module_name)
            return getattr(module, class_name)

        except (ImportError, AttributeError) as e:
            logger.error(f"Failed to import {module_path}: {e}")
            return None

    def list_modules(self, stage: str = None) -> Dict[str, Any]:
        """
        List available modules

        Args:
            stage: Filter by stage (optional)

        Returns:
            Dictionary of available modules
        """
        if stage:
            return {stage: self.module_registry.get(stage, {})}
        return self.module_registry

    def reload_module(self, stage: str, module_name: str):
        """
        Reload module (useful for development)

        Args:
            stage: Attack stage
            module_name: Module name
        """
        cache_key = f"{stage}.{module_name}"
        if cache_key in self.modules:
            del self.modules[cache_key]
        return self.get_module(stage, module_name)


def main():
    """Test module loader"""
    loader = ModuleLoader()

    print("\nAvailable Modules:")
    print("="*60)

    for stage, modules in loader.list_modules().items():
        print(f"\n{stage.upper()}:")
        for module_name in modules.keys():
            print(f"  - {module_name}")


if __name__ == '__main__':
    main()
