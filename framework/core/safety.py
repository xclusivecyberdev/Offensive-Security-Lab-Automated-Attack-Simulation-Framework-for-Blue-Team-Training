"""
Safety Module - Critical safety checks and validations
Ensures the framework only operates in authorized lab environments
"""

import ipaddress
import os
import socket
import sys
from pathlib import Path
from typing import List, Dict, Any
import yaml
import logging
from colorlog import ColoredFormatter

# Setup colored logging
log_format = '%(log_color)s[%(levelname)s]%(reset)s %(message)s'
formatter = ColoredFormatter(
    log_format,
    log_colors={
        'DEBUG': 'cyan',
        'INFO': 'green',
        'WARNING': 'yellow',
        'ERROR': 'red',
        'CRITICAL': 'red,bg_white',
    }
)

handler = logging.StreamHandler()
handler.setFormatter(formatter)
logger = logging.getLogger(__name__)
logger.addHandler(handler)
logger.setLevel(logging.INFO)


class SafetyValidator:
    """
    Validates all safety constraints before allowing attack execution
    """

    def __init__(self, config_path: str = None):
        """
        Initialize safety validator with configuration

        Args:
            config_path: Path to configuration file
        """
        self.config = self._load_config(config_path)
        self.safety_config = self.config.get('safety', {})
        self.allowed_networks = [
            ipaddress.ip_network(net)
            for net in self.safety_config.get('allowed_networks', [])
        ]
        self.blocked_networks = [
            ipaddress.ip_network(net)
            for net in self.safety_config.get('blocked_networks', [])
        ]

    def _load_config(self, config_path: str = None) -> Dict[str, Any]:
        """Load configuration file"""
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / 'config' / 'config.yaml'

        if not os.path.exists(config_path):
            logger.warning(f"Config file not found: {config_path}")
            logger.warning("Using example config - PLEASE CONFIGURE config.yaml!")
            config_path = Path(__file__).parent.parent.parent / 'config' / 'config.example.yaml'

        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return {}

    def validate_target_ip(self, target_ip: str) -> bool:
        """
        Validate that target IP is within allowed ranges

        Args:
            target_ip: IP address to validate

        Returns:
            True if IP is allowed, False otherwise
        """
        try:
            target = ipaddress.ip_address(target_ip)

            # Check if in blocked networks
            for blocked_net in self.blocked_networks:
                if target in blocked_net:
                    logger.error(f"❌ Target {target_ip} is in BLOCKED network: {blocked_net}")
                    return False

            # Check if in allowed networks
            for allowed_net in self.allowed_networks:
                if target in allowed_net:
                    logger.info(f"✓ Target {target_ip} is in allowed network: {allowed_net}")
                    return True

            logger.error(f"❌ Target {target_ip} is NOT in any allowed network")
            logger.error(f"Allowed networks: {[str(net) for net in self.allowed_networks]}")
            return False

        except ValueError as e:
            logger.error(f"❌ Invalid IP address: {target_ip} - {e}")
            return False

    def check_isolation_markers(self) -> bool:
        """
        Check for isolation markers that indicate lab environment

        Returns:
            True if markers found, False otherwise
        """
        markers = self.safety_config.get('isolation_markers', [])

        if not markers:
            logger.warning("⚠️  No isolation markers configured")
            return True  # Don't block if not configured

        found_markers = []
        for marker in markers:
            if os.path.exists(marker):
                found_markers.append(marker)
                logger.info(f"✓ Found isolation marker: {marker}")

        if found_markers:
            logger.info(f"✓ Lab environment confirmed ({len(found_markers)} markers)")
            return True
        else:
            logger.warning("⚠️  No isolation markers found - may not be in lab environment!")
            return False

    def require_confirmation(self, scenario_name: str, targets: List[str]) -> bool:
        """
        Require user confirmation before execution

        Args:
            scenario_name: Name of scenario to execute
            targets: List of target IPs

        Returns:
            True if user confirms, False otherwise
        """
        if not self.safety_config.get('require_confirmation', True):
            return True

        print("\n" + "="*60)
        print("⚠️  ATTACK SIMULATION ABOUT TO START")
        print("="*60)
        print(f"Scenario: {scenario_name}")
        print(f"Targets:  {', '.join(targets)}")
        print("="*60)
        print("\n⚠️  WARNING: This will execute simulated attacks")
        print("⚠️  Ensure you have authorization for this activity")
        print("⚠️  Ensure you are in an isolated lab environment")
        print("\n")

        response = input("Type 'YES I AUTHORIZE THIS' to continue: ")

        if response.strip() == "YES I AUTHORIZE THIS":
            logger.info("✓ User authorization confirmed")
            return True
        else:
            logger.warning("❌ User did not authorize - aborting")
            return False

    def validate_scenario(self, scenario: Dict[str, Any]) -> bool:
        """
        Validate entire scenario for safety

        Args:
            scenario: Scenario dictionary

        Returns:
            True if scenario is safe, False otherwise
        """
        logger.info(f"Validating scenario: {scenario.get('name', 'Unknown')}")

        # Extract all target IPs from scenario
        targets = []

        # From targets section
        if 'targets' in scenario:
            for target in scenario['targets']:
                if 'ip' in target:
                    targets.append(target['ip'])

        # From steps
        if 'steps' in scenario:
            for step in scenario['steps']:
                params = step.get('params', {})
                if 'target' in params:
                    targets.append(params['target'])
                if 'ip' in params:
                    targets.append(params['ip'])
                if 'host' in params:
                    targets.append(params['host'])

        if not targets:
            logger.warning("⚠️  No targets found in scenario")
            return False

        logger.info(f"Found {len(targets)} target(s): {targets}")

        # Validate each target
        all_valid = True
        for target in targets:
            # Skip if not an IP (might be hostname)
            try:
                ipaddress.ip_address(target)
            except ValueError:
                logger.warning(f"⚠️  '{target}' is not an IP address - attempting DNS resolution")
                try:
                    resolved_ip = socket.gethostbyname(target)
                    logger.info(f"Resolved {target} -> {resolved_ip}")
                    target = resolved_ip
                except socket.gaierror:
                    logger.error(f"❌ Could not resolve hostname: {target}")
                    all_valid = False
                    continue

            if not self.validate_target_ip(target):
                all_valid = False

        return all_valid

    def display_safety_banner(self):
        """Display prominent safety warning banner"""
        banner = """
╔═══════════════════════════════════════════════════════════════════════╗
║                                                                       ║
║                     ⚠️  SECURITY WARNING ⚠️                          ║
║                                                                       ║
║          OFFENSIVE SECURITY ATTACK SIMULATION FRAMEWORK              ║
║                                                                       ║
║                    FOR AUTHORIZED LAB USE ONLY                       ║
║                                                                       ║
║  ❌ NEVER use on production systems                                  ║
║  ❌ NEVER use without written authorization                          ║
║  ❌ NEVER use on networks you don't own                              ║
║  ✅ ONLY use in isolated lab environments                            ║
║                                                                       ║
║  Unauthorized use may violate computer fraud and abuse laws.         ║
║  Users are solely responsible for legal and ethical use.             ║
║                                                                       ║
╚═══════════════════════════════════════════════════════════════════════╝
        """
        print(banner)

    def pre_execution_check(self, scenario: Dict[str, Any]) -> bool:
        """
        Perform all pre-execution safety checks

        Args:
            scenario: Scenario to validate

        Returns:
            True if all checks pass, False otherwise
        """
        self.display_safety_banner()

        logger.info("Starting pre-execution safety checks...")

        # Check 1: Validate scenario
        if not self.validate_scenario(scenario):
            logger.error("❌ Scenario validation failed")
            return False

        # Check 2: Check isolation markers
        if not self.check_isolation_markers():
            logger.warning("⚠️  Isolation markers not found")
            if self.safety_config.get('require_isolation_markers', False):
                logger.error("❌ Isolation markers required but not found")
                return False

        # Check 3: User confirmation
        targets = []
        if 'targets' in scenario:
            targets = [t.get('ip', t.get('hostname', 'Unknown')) for t in scenario['targets']]

        if not self.require_confirmation(scenario.get('name', 'Unknown'), targets):
            logger.error("❌ User confirmation failed")
            return False

        logger.info("✓ All safety checks passed")
        return True


class EmergencyStop:
    """Emergency stop mechanism for halting all operations"""

    _stop_flag = False

    @classmethod
    def activate(cls):
        """Activate emergency stop"""
        cls._stop_flag = True
        logger.critical("🚨 EMERGENCY STOP ACTIVATED 🚨")

    @classmethod
    def is_active(cls) -> bool:
        """Check if emergency stop is active"""
        return cls._stop_flag

    @classmethod
    def reset(cls):
        """Reset emergency stop"""
        cls._stop_flag = False
        logger.info("Emergency stop reset")


def main():
    """Test safety validator"""
    validator = SafetyValidator()
    validator.display_safety_banner()

    # Test IP validation
    test_ips = [
        "192.168.100.10",  # Should be allowed (if in config)
        "8.8.8.8",         # Should be blocked
        "10.10.10.5",      # Depends on config
    ]

    for ip in test_ips:
        result = validator.validate_target_ip(ip)
        print(f"{ip}: {'✓ ALLOWED' if result else '❌ BLOCKED'}")


if __name__ == "__main__":
    main()
