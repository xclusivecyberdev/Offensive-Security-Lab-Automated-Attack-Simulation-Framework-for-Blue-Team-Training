"""
Scenario Parser - Load and validate attack scenario definitions
Supports YAML and JSON formats with schema validation
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any, List
import logging
from jsonschema import validate, ValidationError, Draft7Validator

logger = logging.getLogger(__name__)


class ScenarioParser:
    """
    Parse and validate attack scenario definitions
    """

    # JSON Schema for scenario validation
    SCENARIO_SCHEMA = {
        "type": "object",
        "required": ["name", "description", "steps"],
        "properties": {
            "name": {"type": "string"},
            "description": {"type": "string"},
            "difficulty": {
                "type": "string",
                "enum": ["beginner", "intermediate", "advanced", "expert"]
            },
            "author": {"type": "string"},
            "version": {"type": "string"},
            "mitre_attack": {
                "type": "array",
                "items": {"type": "string"}
            },
            "targets": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "hostname": {"type": "string"},
                        "ip": {"type": "string"},
                        "os": {"type": "string", "enum": ["linux", "windows", "macos"]},
                        "role": {"type": "string"},
                        "credentials": {"type": "object"}
                    }
                }
            },
            "steps": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["stage", "module"],
                    "properties": {
                        "stage": {
                            "type": "string",
                            "enum": [
                                "reconnaissance",
                                "initial_access",
                                "privilege_escalation",
                                "lateral_movement",
                                "persistence",
                                "exfiltration",
                                "cleanup"
                            ]
                        },
                        "module": {"type": "string"},
                        "description": {"type": "string"},
                        "params": {"type": "object"},
                        "timeout": {"type": "number"},
                        "retry": {"type": "number"},
                        "continue_on_failure": {"type": "boolean"},
                        "mitre_technique": {"type": "string"}
                    }
                }
            },
            "learning_objectives": {
                "type": "array",
                "items": {"type": "string"}
            },
            "expected_artifacts": {
                "type": "array",
                "items": {"type": "string"}
            },
            "detection_strategies": {
                "type": "array",
                "items": {"type": "string"}
            }
        }
    }

    def __init__(self, scenarios_dir: str = None):
        """
        Initialize scenario parser

        Args:
            scenarios_dir: Directory containing scenario files
        """
        if scenarios_dir is None:
            self.scenarios_dir = Path(__file__).parent.parent.parent / 'scenarios'
        else:
            self.scenarios_dir = Path(scenarios_dir)

        self.validator = Draft7Validator(self.SCENARIO_SCHEMA)

    def load_scenario(self, scenario_path: str) -> Dict[str, Any]:
        """
        Load scenario from file

        Args:
            scenario_path: Path to scenario file (YAML or JSON)

        Returns:
            Parsed scenario dictionary

        Raises:
            FileNotFoundError: If scenario file not found
            ValidationError: If scenario is invalid
        """
        path = Path(scenario_path)

        if not path.exists():
            # Try relative to scenarios directory
            path = self.scenarios_dir / scenario_path
            if not path.exists():
                raise FileNotFoundError(f"Scenario not found: {scenario_path}")

        logger.info(f"Loading scenario from: {path}")

        # Load based on file extension
        with open(path, 'r') as f:
            if path.suffix in ['.yaml', '.yml']:
                scenario = yaml.safe_load(f)
            elif path.suffix == '.json':
                scenario = json.load(f)
            else:
                raise ValueError(f"Unsupported file format: {path.suffix}")

        # Validate scenario
        self.validate_scenario(scenario)

        logger.info(f"Successfully loaded scenario: {scenario.get('name')}")
        return scenario

    def validate_scenario(self, scenario: Dict[str, Any]) -> bool:
        """
        Validate scenario against schema

        Args:
            scenario: Scenario dictionary to validate

        Returns:
            True if valid

        Raises:
            ValidationError: If scenario is invalid
        """
        try:
            validate(instance=scenario, schema=self.SCENARIO_SCHEMA)
            logger.info("✓ Scenario schema validation passed")
            return True
        except ValidationError as e:
            logger.error(f"❌ Scenario validation failed: {e.message}")
            logger.error(f"Failed at: {' -> '.join(str(x) for x in e.path)}")
            raise

    def list_scenarios(self) -> List[Dict[str, Any]]:
        """
        List all available scenarios

        Returns:
            List of scenario metadata
        """
        scenarios = []

        if not self.scenarios_dir.exists():
            logger.warning(f"Scenarios directory not found: {self.scenarios_dir}")
            return scenarios

        for scenario_file in self.scenarios_dir.glob("*.yaml"):
            try:
                scenario = self.load_scenario(scenario_file)
                scenarios.append({
                    'name': scenario.get('name'),
                    'description': scenario.get('description'),
                    'difficulty': scenario.get('difficulty'),
                    'file': str(scenario_file),
                    'mitre_techniques': scenario.get('mitre_attack', [])
                })
            except Exception as e:
                logger.warning(f"Failed to load {scenario_file}: {e}")

        return scenarios

    def get_scenario_by_name(self, name: str) -> Dict[str, Any]:
        """
        Find and load scenario by name

        Args:
            name: Scenario name

        Returns:
            Scenario dictionary

        Raises:
            FileNotFoundError: If scenario not found
        """
        scenarios = self.list_scenarios()
        for scenario_meta in scenarios:
            if scenario_meta['name'].lower() == name.lower():
                return self.load_scenario(scenario_meta['file'])

        raise FileNotFoundError(f"No scenario found with name: {name}")

    def get_scenarios_by_difficulty(self, difficulty: str) -> List[Dict[str, Any]]:
        """
        Get all scenarios matching difficulty level

        Args:
            difficulty: Difficulty level

        Returns:
            List of scenarios
        """
        scenarios = self.list_scenarios()
        return [s for s in scenarios if s.get('difficulty') == difficulty]

    def get_scenarios_by_mitre_technique(self, technique: str) -> List[Dict[str, Any]]:
        """
        Get scenarios that include specific MITRE ATT&CK technique

        Args:
            technique: MITRE technique ID (e.g., T1595)

        Returns:
            List of scenarios
        """
        scenarios = self.list_scenarios()
        return [s for s in scenarios if technique in s.get('mitre_techniques', [])]

    def export_scenario(self, scenario: Dict[str, Any], output_path: str, format: str = 'yaml'):
        """
        Export scenario to file

        Args:
            scenario: Scenario dictionary
            output_path: Output file path
            format: Output format (yaml or json)
        """
        path = Path(output_path)

        with open(path, 'w') as f:
            if format == 'yaml':
                yaml.dump(scenario, f, default_flow_style=False, sort_keys=False)
            elif format == 'json':
                json.dump(scenario, f, indent=2)
            else:
                raise ValueError(f"Unsupported format: {format}")

        logger.info(f"Scenario exported to: {path}")

    def create_scenario_template(self) -> Dict[str, Any]:
        """
        Create an empty scenario template

        Returns:
            Scenario template dictionary
        """
        return {
            "name": "New Scenario",
            "description": "Scenario description",
            "difficulty": "beginner",
            "author": "Your Name",
            "version": "1.0",
            "mitre_attack": [
                "T1595",  # Active Scanning
            ],
            "targets": [
                {
                    "hostname": "target-01",
                    "ip": "192.168.100.10",
                    "os": "linux",
                    "role": "web-server"
                }
            ],
            "steps": [
                {
                    "stage": "reconnaissance",
                    "module": "port_scan",
                    "description": "Scan target for open ports",
                    "params": {
                        "target": "192.168.100.10",
                        "ports": "1-1000"
                    },
                    "timeout": 300,
                    "mitre_technique": "T1595.002"
                }
            ],
            "learning_objectives": [
                "Understand basic reconnaissance techniques",
                "Identify network scanning artifacts"
            ],
            "expected_artifacts": [
                "Network traffic logs showing port scan",
                "IDS alerts for scanning activity"
            ],
            "detection_strategies": [
                "Monitor for rapid connection attempts across multiple ports",
                "Alert on common scanning tool signatures"
            ]
        }


def main():
    """Test scenario parser"""
    parser = ScenarioParser()

    # Create and export template
    template = parser.create_scenario_template()
    print("\nScenario Template:")
    print(yaml.dump(template, default_flow_style=False))

    # List available scenarios
    print("\nAvailable Scenarios:")
    scenarios = parser.list_scenarios()
    for i, scenario in enumerate(scenarios, 1):
        print(f"{i}. {scenario['name']} ({scenario['difficulty']})")
        print(f"   {scenario['description']}")
        print(f"   MITRE: {', '.join(scenario['mitre_techniques'])}")


if __name__ == "__main__":
    main()
