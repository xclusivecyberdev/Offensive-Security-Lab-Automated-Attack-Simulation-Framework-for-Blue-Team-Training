#!/usr/bin/env python3
"""
Main Execution Engine - Entry point for attack scenario execution
Coordinates all components: safety, parsing, orchestration, and module loading
"""

import sys
import argparse
import logging
from pathlib import Path
from typing import Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from framework.core.safety import SafetyValidator, EmergencyStop
from framework.core.scenario_parser import ScenarioParser
from framework.core.orchestrator import Orchestrator
from framework.modules.module_loader import ModuleLoader
from framework.utils.logger import setup_logger


class AttackEngine:
    """
    Main attack simulation engine
    """

    def __init__(self, config_path: str = None):
        """
        Initialize attack engine

        Args:
            config_path: Path to configuration file
        """
        self.logger = setup_logger('attack_engine')
        self.safety = SafetyValidator(config_path)
        self.parser = ScenarioParser()
        self.module_loader = ModuleLoader()
        self.orchestrator = Orchestrator(self.module_loader)

        self.logger.info("Attack Engine initialized")

    def execute_scenario(self, scenario_path: str, dry_run: bool = False):
        """
        Execute attack scenario

        Args:
            scenario_path: Path to scenario file or scenario name
            dry_run: If True, only validate without executing

        Returns:
            ScenarioExecution object
        """
        try:
            # Load scenario
            self.logger.info(f"Loading scenario: {scenario_path}")
            scenario = self._load_scenario(scenario_path)

            # Safety checks
            self.logger.info("Performing safety checks...")
            if not self.safety.pre_execution_check(scenario):
                self.logger.error("Safety checks failed - aborting execution")
                return None

            if dry_run:
                self.logger.info("✓ Dry run mode - scenario validated successfully")
                self._print_scenario_summary(scenario)
                return None

            # Execute scenario
            self.logger.info("Starting scenario execution...")
            execution = self.orchestrator.execute_scenario(scenario)

            # Print results
            self._print_execution_results(execution)

            return execution

        except KeyboardInterrupt:
            self.logger.warning("\n🚨 Execution interrupted by user")
            EmergencyStop.activate()
            return None
        except Exception as e:
            self.logger.error(f"Execution failed: {e}", exc_info=True)
            return None

    def _load_scenario(self, scenario_path: str):
        """
        Load scenario from path or name

        Args:
            scenario_path: File path or scenario name

        Returns:
            Scenario dictionary
        """
        # Try loading as file path first
        if Path(scenario_path).exists():
            return self.parser.load_scenario(scenario_path)

        # Try loading by name
        try:
            return self.parser.get_scenario_by_name(scenario_path)
        except FileNotFoundError:
            # Last resort: try in scenarios directory
            scenarios_dir = Path(__file__).parent.parent.parent / 'scenarios'
            full_path = scenarios_dir / scenario_path
            return self.parser.load_scenario(str(full_path))

    def _print_scenario_summary(self, scenario: dict):
        """Print scenario summary"""
        print("\n" + "="*60)
        print("SCENARIO SUMMARY")
        print("="*60)
        print(f"Name:        {scenario.get('name')}")
        print(f"Description: {scenario.get('description')}")
        print(f"Difficulty:  {scenario.get('difficulty')}")
        print(f"Steps:       {len(scenario.get('steps', []))}")

        print("\nMITRE ATT&CK Techniques:")
        for technique in scenario.get('mitre_attack', []):
            print(f"  - {technique}")

        print("\nTargets:")
        for target in scenario.get('targets', []):
            print(f"  - {target.get('hostname', 'Unknown')} ({target.get('ip', 'N/A')})")

        print("\nAttack Chain:")
        for i, step in enumerate(scenario.get('steps', []), 1):
            print(f"  {i}. [{step['stage']}] {step.get('description', step['module'])}")

        if scenario.get('learning_objectives'):
            print("\nLearning Objectives:")
            for obj in scenario['learning_objectives']:
                print(f"  - {obj}")

        print("="*60 + "\n")

    def _print_execution_results(self, execution):
        """Print execution results"""
        print("\n" + "="*60)
        print("EXECUTION RESULTS")
        print("="*60)
        print(f"Execution ID: {execution.execution_id}")
        print(f"Scenario:     {execution.name}")
        print(f"Status:       {execution.status.value.upper()}")

        if execution.start_time and execution.end_time:
            duration = (execution.end_time - execution.start_time).total_seconds()
            print(f"Duration:     {duration:.2f} seconds")

        print("\nStep Results:")
        for step in execution.steps:
            status_icon = {
                'success': '✓',
                'failed': '✗',
                'skipped': '⊘',
                'pending': '○'
            }.get(step.status.value, '?')

            print(f"  {status_icon} Step {step.step_number}: {step.description} [{step.status.value}]")
            if step.error:
                print(f"    Error: {step.error}")

        # Print artifacts generated
        all_artifacts = []
        for step in execution.steps:
            all_artifacts.extend(step.artifacts)

        if all_artifacts:
            print("\nGenerated Artifacts:")
            for artifact in all_artifacts:
                print(f"  - {artifact}")

        print("="*60 + "\n")

    def list_scenarios(self, difficulty: str = None):
        """
        List available scenarios

        Args:
            difficulty: Filter by difficulty level
        """
        if difficulty:
            scenarios = self.parser.get_scenarios_by_difficulty(difficulty)
        else:
            scenarios = self.parser.list_scenarios()

        print("\n" + "="*60)
        print("AVAILABLE SCENARIOS")
        print("="*60)

        for i, scenario in enumerate(scenarios, 1):
            print(f"\n{i}. {scenario['name']}")
            print(f"   Difficulty: {scenario.get('difficulty', 'N/A')}")
            print(f"   {scenario.get('description', 'No description')}")
            print(f"   File: {scenario['file']}")

            if scenario.get('mitre_techniques'):
                techniques = ', '.join(scenario['mitre_techniques'][:3])
                if len(scenario['mitre_techniques']) > 3:
                    techniques += f" (+{len(scenario['mitre_techniques']) - 3} more)"
                print(f"   MITRE: {techniques}")

        print("="*60 + "\n")

    def validate_scenario(self, scenario_path: str):
        """
        Validate scenario without executing

        Args:
            scenario_path: Path to scenario file
        """
        try:
            scenario = self._load_scenario(scenario_path)
            self.parser.validate_scenario(scenario)
            self.safety.validate_scenario(scenario)

            print("\n✓ Scenario validation passed")
            self._print_scenario_summary(scenario)

        except Exception as e:
            print(f"\n✗ Scenario validation failed: {e}")
            sys.exit(1)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Offensive Security Attack Simulation Framework',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Execute a scenario
  python engine.py --scenario scenarios/basic_recon.yaml

  # Dry run (validate only)
  python engine.py --scenario basic_recon --dry-run

  # List all scenarios
  python engine.py --list

  # List scenarios by difficulty
  python engine.py --list --difficulty intermediate

  # Validate a scenario
  python engine.py --validate scenarios/custom_scenario.yaml

⚠️  WARNING: Only use in authorized lab environments!
        """
    )

    parser.add_argument(
        '--scenario', '-s',
        help='Scenario file path or name to execute'
    )

    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='Validate scenario without executing'
    )

    parser.add_argument(
        '--list', '-l',
        action='store_true',
        help='List available scenarios'
    )

    parser.add_argument(
        '--difficulty',
        choices=['beginner', 'intermediate', 'advanced', 'expert'],
        help='Filter scenarios by difficulty'
    )

    parser.add_argument(
        '--validate', '-v',
        help='Validate scenario file'
    )

    parser.add_argument(
        '--config', '-c',
        help='Path to configuration file'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    # Set logging level
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)

    # Create engine
    engine = AttackEngine(args.config)

    # Execute commands
    if args.list:
        engine.list_scenarios(args.difficulty)

    elif args.validate:
        engine.validate_scenario(args.validate)

    elif args.scenario:
        engine.execute_scenario(args.scenario, args.dry_run)

    else:
        parser.print_help()


if __name__ == '__main__':
    main()
