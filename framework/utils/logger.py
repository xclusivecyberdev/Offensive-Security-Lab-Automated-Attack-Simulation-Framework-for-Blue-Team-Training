"""
Logging Utilities - Comprehensive logging for attack simulations
Supports multiple formats: JSON, syslog, CEF, and human-readable
"""

import logging
import json
from datetime import datetime
from pathlib import Path
from logging.handlers import RotatingFileHandler, SysLogHandler
from typing import Dict, Any
import socket


class JSONFormatter(logging.Formatter):
    """Format logs as JSON"""

    def format(self, record):
        """Format log record as JSON"""
        log_data = {
            'timestamp': datetime.utcfromtimestamp(record.created).isoformat() + 'Z',
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }

        # Add extra fields
        if hasattr(record, 'attack_stage'):
            log_data['attack_stage'] = record.attack_stage
        if hasattr(record, 'mitre_technique'):
            log_data['mitre_technique'] = record.mitre_technique
        if hasattr(record, 'target'):
            log_data['target'] = record.target
        if hasattr(record, 'execution_id'):
            log_data['execution_id'] = record.execution_id

        # Add exception info if present
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)

        return json.dumps(log_data)


class CEFFormatter(logging.Formatter):
    """Format logs in Common Event Format (CEF)"""

    def format(self, record):
        """Format log record as CEF"""
        # CEF Format: CEF:Version|Device Vendor|Device Product|Device Version|Signature ID|Name|Severity|Extension

        severity_map = {
            'DEBUG': 1,
            'INFO': 3,
            'WARNING': 5,
            'ERROR': 8,
            'CRITICAL': 10
        }

        severity = severity_map.get(record.levelname, 5)
        timestamp = datetime.utcfromtimestamp(record.created).strftime('%b %d %Y %H:%M:%S')

        extensions = {
            'rt': timestamp,
            'msg': record.getMessage(),
            'src': getattr(record, 'source_ip', 'unknown'),
            'dst': getattr(record, 'target', 'unknown'),
            'act': getattr(record, 'attack_stage', 'unknown'),
            'cs1': getattr(record, 'mitre_technique', ''),
            'cs1Label': 'MITRETechnique'
        }

        extension_str = ' '.join([f"{k}={v}" for k, v in extensions.items()])

        cef_log = (
            f"CEF:0|OffensiveLab|AttackSimulator|1.0|{record.levelname}|"
            f"{record.name}|{severity}|{extension_str}"
        )

        return cef_log


class AttackLogger:
    """
    Specialized logger for attack simulations
    """

    def __init__(self, name: str, log_dir: str = './logs', config: Dict[str, Any] = None):
        """
        Initialize attack logger

        Args:
            name: Logger name
            log_dir: Directory for log files
            config: Logging configuration
        """
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.config = config or {}

        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        self.logger.handlers = []  # Clear existing handlers

        self._setup_handlers()

    def _setup_handlers(self):
        """Setup log handlers based on configuration"""

        log_format = self.config.get('logging', {}).get('format', 'text')

        # Console handler (always enabled)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)

        # File handler
        log_file = self.log_dir / f"{self.name}.log"
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)

        # Set formatter based on config
        if log_format == 'json':
            file_handler.setFormatter(JSONFormatter())
        elif log_format == 'cef':
            file_handler.setFormatter(CEFFormatter())
        else:
            file_handler.setFormatter(console_formatter)

        self.logger.addHandler(file_handler)

        # SIEM handler (syslog)
        siem_config = self.config.get('logging', {}).get('siem', {})
        if siem_config.get('enabled', False):
            self._setup_siem_handler(siem_config)

    def _setup_siem_handler(self, siem_config: Dict[str, Any]):
        """
        Setup SIEM integration handler

        Args:
            siem_config: SIEM configuration
        """
        host = siem_config.get('host')
        port = siem_config.get('port', 514)
        protocol = siem_config.get('protocol', 'udp')

        if not host:
            return

        try:
            socktype = socket.SOCK_DGRAM if protocol == 'udp' else socket.SOCK_STREAM
            syslog_handler = SysLogHandler(
                address=(host, port),
                socktype=socktype
            )

            # Use CEF format for SIEM
            syslog_handler.setFormatter(CEFFormatter())
            syslog_handler.setLevel(logging.INFO)

            self.logger.addHandler(syslog_handler)
            self.logger.info(f"SIEM logging enabled: {host}:{port}/{protocol}")

        except Exception as e:
            self.logger.warning(f"Failed to setup SIEM handler: {e}")

    def log_attack_step(self, stage: str, technique: str, target: str,
                       message: str, level: str = 'INFO', **kwargs):
        """
        Log attack step with enriched metadata

        Args:
            stage: Attack stage (reconnaissance, initial_access, etc.)
            technique: MITRE ATT&CK technique ID
            target: Target IP or hostname
            message: Log message
            level: Log level
            **kwargs: Additional fields
        """
        extra = {
            'attack_stage': stage,
            'mitre_technique': technique,
            'target': target,
            **kwargs
        }

        log_func = getattr(self.logger, level.lower(), self.logger.info)
        log_func(message, extra=extra)

    def log_artifact(self, artifact_type: str, artifact_path: str,
                    description: str, **kwargs):
        """
        Log artifact generation

        Args:
            artifact_type: Type of artifact (log, file, registry, etc.)
            artifact_path: Path to artifact
            description: Description
            **kwargs: Additional metadata
        """
        extra = {
            'artifact_type': artifact_type,
            'artifact_path': artifact_path,
            **kwargs
        }

        self.logger.info(f"Artifact generated: {description}", extra=extra)

    def log_execution_start(self, execution_id: str, scenario_name: str,
                           targets: list):
        """
        Log execution start

        Args:
            execution_id: Execution identifier
            scenario_name: Scenario name
            targets: List of targets
        """
        extra = {
            'execution_id': execution_id,
            'scenario_name': scenario_name,
            'targets': ','.join(targets),
            'event_type': 'execution_start'
        }

        self.logger.info(
            f"Starting scenario execution: {scenario_name}",
            extra=extra
        )

    def log_execution_end(self, execution_id: str, status: str,
                         duration: float, **kwargs):
        """
        Log execution end

        Args:
            execution_id: Execution identifier
            status: Execution status
            duration: Duration in seconds
            **kwargs: Additional metadata
        """
        extra = {
            'execution_id': execution_id,
            'status': status,
            'duration_seconds': duration,
            'event_type': 'execution_end',
            **kwargs
        }

        self.logger.info(
            f"Execution completed: {status} (duration: {duration:.2f}s)",
            extra=extra
        )


def setup_logger(name: str, config: Dict[str, Any] = None) -> AttackLogger:
    """
    Setup and return an attack logger

    Args:
        name: Logger name
        config: Configuration dictionary

    Returns:
        AttackLogger instance
    """
    return AttackLogger(name, config=config)


def main():
    """Test logger"""
    logger = setup_logger('test_logger')

    logger.logger.info("This is a test info message")
    logger.logger.warning("This is a test warning")
    logger.logger.error("This is a test error")

    logger.log_attack_step(
        stage='reconnaissance',
        technique='T1595.002',
        target='192.168.100.10',
        message='Port scan initiated'
    )

    logger.log_artifact(
        artifact_type='network_log',
        artifact_path='/var/log/scan.log',
        description='Port scan results'
    )

    print(f"\nLogs written to: {logger.log_dir}")


if __name__ == '__main__':
    main()
