"""
Orchestrator - Coordinates attack scenario execution
Manages step execution, state tracking, and error handling
"""

import time
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum
import json
from pathlib import Path

logger = logging.getLogger(__name__)


class ExecutionStatus(Enum):
    """Execution status enumeration"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    STOPPED = "stopped"


class AttackStep:
    """Represents a single attack step"""

    def __init__(self, step_data: Dict[str, Any], step_number: int):
        """
        Initialize attack step

        Args:
            step_data: Step configuration dictionary
            step_number: Step number in sequence
        """
        self.step_number = step_number
        self.stage = step_data.get('stage')
        self.module = step_data.get('module')
        self.description = step_data.get('description', f"{self.stage}/{self.module}")
        self.params = step_data.get('params', {})
        self.timeout = step_data.get('timeout', 300)
        self.retry = step_data.get('retry', 0)
        self.continue_on_failure = step_data.get('continue_on_failure', False)
        self.mitre_technique = step_data.get('mitre_technique', '')

        self.status = ExecutionStatus.PENDING
        self.start_time = None
        self.end_time = None
        self.result = None
        self.error = None
        self.artifacts = []
        self.logs = []

    def start(self):
        """Mark step as started"""
        self.status = ExecutionStatus.RUNNING
        self.start_time = datetime.now()
        logger.info(f"[Step {self.step_number}] Starting: {self.description}")

    def complete(self, result: Any, artifacts: List[str] = None):
        """
        Mark step as completed successfully

        Args:
            result: Execution result
            artifacts: List of generated artifacts
        """
        self.status = ExecutionStatus.SUCCESS
        self.end_time = datetime.now()
        self.result = result
        self.artifacts = artifacts or []
        duration = (self.end_time - self.start_time).total_seconds()
        logger.info(f"[Step {self.step_number}] Completed in {duration:.2f}s")

    def fail(self, error: str):
        """
        Mark step as failed

        Args:
            error: Error message
        """
        self.status = ExecutionStatus.FAILED
        self.end_time = datetime.now()
        self.error = error
        duration = (self.end_time - self.start_time).total_seconds() if self.start_time else 0
        logger.error(f"[Step {self.step_number}] Failed after {duration:.2f}s: {error}")

    def skip(self, reason: str):
        """
        Mark step as skipped

        Args:
            reason: Reason for skipping
        """
        self.status = ExecutionStatus.SKIPPED
        self.error = reason
        logger.warning(f"[Step {self.step_number}] Skipped: {reason}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'step_number': self.step_number,
            'stage': self.stage,
            'module': self.module,
            'description': self.description,
            'params': self.params,
            'mitre_technique': self.mitre_technique,
            'status': self.status.value,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'result': str(self.result) if self.result else None,
            'error': self.error,
            'artifacts': self.artifacts,
            'logs': self.logs
        }


class ScenarioExecution:
    """Manages execution of a complete attack scenario"""

    def __init__(self, scenario: Dict[str, Any], execution_id: str = None):
        """
        Initialize scenario execution

        Args:
            scenario: Scenario dictionary
            execution_id: Unique execution identifier
        """
        self.scenario = scenario
        self.execution_id = execution_id or self._generate_execution_id()
        self.name = scenario.get('name')
        self.steps = [AttackStep(step_data, i+1) for i, step_data in enumerate(scenario.get('steps', []))]

        self.status = ExecutionStatus.PENDING
        self.start_time = None
        self.end_time = None
        self.current_step = 0
        self.kill_chain = self._build_kill_chain()

    def _generate_execution_id(self) -> str:
        """Generate unique execution ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"exec_{timestamp}"

    def _build_kill_chain(self) -> Dict[str, List[int]]:
        """
        Build kill chain mapping stages to step numbers

        Returns:
            Dictionary mapping stages to step numbers
        """
        kill_chain = {}
        for step in self.steps:
            if step.stage not in kill_chain:
                kill_chain[step.stage] = []
            kill_chain[step.stage].append(step.step_number)
        return kill_chain

    def start(self):
        """Start scenario execution"""
        self.status = ExecutionStatus.RUNNING
        self.start_time = datetime.now()
        logger.info(f"="*60)
        logger.info(f"Starting scenario execution: {self.name}")
        logger.info(f"Execution ID: {self.execution_id}")
        logger.info(f"Total steps: {len(self.steps)}")
        logger.info(f"="*60)

    def complete(self):
        """Complete scenario execution"""
        self.status = ExecutionStatus.SUCCESS
        self.end_time = datetime.now()
        duration = (self.end_time - self.start_time).total_seconds()

        success_count = sum(1 for s in self.steps if s.status == ExecutionStatus.SUCCESS)
        failed_count = sum(1 for s in self.steps if s.status == ExecutionStatus.FAILED)

        logger.info(f"="*60)
        logger.info(f"Scenario execution completed: {self.name}")
        logger.info(f"Duration: {duration:.2f} seconds")
        logger.info(f"Success: {success_count}/{len(self.steps)}")
        logger.info(f"Failed: {failed_count}/{len(self.steps)}")
        logger.info(f"="*60)

    def fail(self, error: str):
        """
        Mark scenario as failed

        Args:
            error: Error message
        """
        self.status = ExecutionStatus.FAILED
        self.end_time = datetime.now()
        logger.error(f"Scenario execution failed: {error}")

    def get_next_step(self) -> Optional[AttackStep]:
        """
        Get next step to execute

        Returns:
            Next attack step or None if complete
        """
        if self.current_step < len(self.steps):
            return self.steps[self.current_step]
        return None

    def advance_step(self):
        """Advance to next step"""
        self.current_step += 1

    def get_progress(self) -> Dict[str, Any]:
        """
        Get execution progress

        Returns:
            Progress information dictionary
        """
        completed = sum(1 for s in self.steps if s.status in [ExecutionStatus.SUCCESS, ExecutionStatus.FAILED, ExecutionStatus.SKIPPED])
        progress_pct = (completed / len(self.steps) * 100) if self.steps else 0

        return {
            'execution_id': self.execution_id,
            'scenario_name': self.name,
            'status': self.status.value,
            'current_step': self.current_step,
            'total_steps': len(self.steps),
            'progress_percentage': progress_pct,
            'elapsed_time': (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        }

    def get_attack_path(self) -> List[Dict[str, Any]]:
        """
        Get attack path visualization data

        Returns:
            List of attack path nodes
        """
        path = []
        for step in self.steps:
            node = {
                'step': step.step_number,
                'stage': step.stage,
                'technique': step.mitre_technique,
                'target': step.params.get('target', step.params.get('ip', 'Unknown')),
                'status': step.status.value,
                'timestamp': step.start_time.isoformat() if step.start_time else None
            }
            path.append(node)
        return path

    def to_dict(self) -> Dict[str, Any]:
        """Convert execution to dictionary"""
        return {
            'execution_id': self.execution_id,
            'scenario_name': self.name,
            'status': self.status.value,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'steps': [step.to_dict() for step in self.steps],
            'kill_chain': self.kill_chain,
            'progress': self.get_progress()
        }

    def save_state(self, output_dir: str = "./logs"):
        """
        Save execution state to file

        Args:
            output_dir: Directory to save state
        """
        output_path = Path(output_dir) / f"{self.execution_id}.json"
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)

        logger.info(f"Execution state saved to: {output_path}")


class Orchestrator:
    """
    Orchestrates attack scenario execution
    """

    def __init__(self, module_loader):
        """
        Initialize orchestrator

        Args:
            module_loader: Attack module loader instance
        """
        self.module_loader = module_loader
        self.executions = {}  # Track all executions

    def execute_scenario(self, scenario: Dict[str, Any], execution_id: str = None) -> ScenarioExecution:
        """
        Execute attack scenario

        Args:
            scenario: Scenario dictionary
            execution_id: Optional execution ID

        Returns:
            ScenarioExecution object
        """
        execution = ScenarioExecution(scenario, execution_id)
        self.executions[execution.execution_id] = execution

        execution.start()

        try:
            while True:
                step = execution.get_next_step()
                if step is None:
                    break

                # Execute step
                self._execute_step(step, execution)

                # Check if should continue after failure
                if step.status == ExecutionStatus.FAILED and not step.continue_on_failure:
                    logger.error("Step failed and continue_on_failure=False, stopping execution")
                    execution.fail(f"Step {step.step_number} failed")
                    break

                execution.advance_step()

            if execution.status == ExecutionStatus.RUNNING:
                execution.complete()

        except KeyboardInterrupt:
            logger.warning("Execution interrupted by user")
            execution.fail("User interrupted")
        except Exception as e:
            logger.error(f"Execution error: {e}", exc_info=True)
            execution.fail(str(e))

        # Save final state
        execution.save_state()

        return execution

    def _execute_step(self, step: AttackStep, execution: ScenarioExecution):
        """
        Execute single attack step

        Args:
            step: Attack step to execute
            execution: Parent scenario execution
        """
        step.start()

        try:
            # Get attack module
            module = self.module_loader.get_module(step.stage, step.module)
            if module is None:
                step.fail(f"Module not found: {step.stage}/{step.module}")
                return

            # Execute with retry logic
            attempts = 0
            max_attempts = step.retry + 1

            while attempts < max_attempts:
                attempts += 1
                try:
                    logger.info(f"Executing {step.module} (attempt {attempts}/{max_attempts})")

                    # Execute module
                    result = module.execute(step.params)

                    # Extract artifacts if provided
                    artifacts = result.get('artifacts', []) if isinstance(result, dict) else []

                    step.complete(result, artifacts)
                    break

                except Exception as e:
                    if attempts >= max_attempts:
                        step.fail(str(e))
                    else:
                        logger.warning(f"Attempt {attempts} failed, retrying: {e}")
                        time.sleep(2)  # Wait before retry

        except Exception as e:
            logger.error(f"Step execution error: {e}", exc_info=True)
            step.fail(str(e))

    def get_execution(self, execution_id: str) -> Optional[ScenarioExecution]:
        """
        Get execution by ID

        Args:
            execution_id: Execution identifier

        Returns:
            ScenarioExecution or None
        """
        return self.executions.get(execution_id)

    def list_executions(self) -> List[Dict[str, Any]]:
        """
        List all executions

        Returns:
            List of execution summaries
        """
        return [
            {
                'execution_id': exec_id,
                'scenario': exec.name,
                'status': exec.status.value,
                'progress': exec.get_progress()
            }
            for exec_id, exec in self.executions.items()
        ]


def main():
    """Test orchestrator"""
    # Mock scenario for testing
    test_scenario = {
        'name': 'Test Scenario',
        'description': 'Test scenario for orchestrator',
        'steps': [
            {
                'stage': 'reconnaissance',
                'module': 'test_module',
                'description': 'Test step',
                'params': {},
                'mitre_technique': 'T1595'
            }
        ]
    }

    execution = ScenarioExecution(test_scenario)
    print("\nExecution Details:")
    print(json.dumps(execution.to_dict(), indent=2))


if __name__ == "__main__":
    main()
