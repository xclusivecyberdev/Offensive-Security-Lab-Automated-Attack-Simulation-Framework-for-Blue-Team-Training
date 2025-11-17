"""
WinRM Handler - Execute commands on remote Windows systems via WinRM
"""

import winrm
import logging
from typing import Dict, Any, Optional
import base64

logger = logging.getLogger(__name__)


class WinRMHandler:
    """
    Handle WinRM connections and command execution on Windows systems
    """

    def __init__(self, hostname: str, username: str, password: str,
                 domain: str = None, port: int = 5985, use_ssl: bool = False,
                 timeout: int = 30):
        """
        Initialize WinRM handler

        Args:
            hostname: Target hostname or IP
            username: Windows username
            password: Windows password
            domain: Windows domain (optional)
            port: WinRM port (5985 for HTTP, 5986 for HTTPS)
            use_ssl: Use HTTPS instead of HTTP
            timeout: Connection timeout in seconds
        """
        self.hostname = hostname
        self.username = f"{domain}\\{username}" if domain else username
        self.password = password
        self.port = port
        self.use_ssl = use_ssl
        self.timeout = timeout

        self.session = None

    def connect(self) -> bool:
        """
        Establish WinRM connection

        Returns:
            True if successful, False otherwise
        """
        try:
            protocol = 'https' if self.use_ssl else 'http'
            endpoint = f"{protocol}://{self.hostname}:{self.port}/wsman"

            self.session = winrm.Session(
                endpoint,
                auth=(self.username, self.password),
                server_cert_validation='ignore' if self.use_ssl else None,
                operation_timeout_sec=self.timeout,
                read_timeout_sec=self.timeout + 10
            )

            # Test connection
            result = self.execute_command('echo test')
            if result.get('success'):
                logger.info(f"✓ WinRM connected to {self.hostname}:{self.port}")
                return True
            else:
                logger.error(f"WinRM connection test failed")
                return False

        except Exception as e:
            logger.error(f"WinRM connection failed to {self.hostname}: {e}")
            return False

    def execute_command(self, command: str, shell: str = 'cmd') -> Dict[str, Any]:
        """
        Execute command on remote Windows system

        Args:
            command: Command to execute
            shell: Shell to use ('cmd' or 'powershell')

        Returns:
            Dictionary with stdout, stderr, exit_code
        """
        if not self.session:
            if not self.connect():
                return {
                    'success': False,
                    'error': 'Not connected',
                    'stdout': '',
                    'stderr': '',
                    'exit_code': -1
                }

        try:
            logger.debug(f"Executing command: {command}")

            if shell.lower() == 'powershell':
                # Execute PowerShell command
                result = self.session.run_ps(command)
            else:
                # Execute CMD command
                result = self.session.run_cmd(command)

            stdout = result.std_out.decode('utf-8', errors='ignore')
            stderr = result.std_err.decode('utf-8', errors='ignore')
            exit_code = result.status_code

            logger.debug(f"Command exit code: {exit_code}")

            return {
                'success': exit_code == 0,
                'stdout': stdout,
                'stderr': stderr,
                'exit_code': exit_code
            }

        except Exception as e:
            logger.error(f"Command execution failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'stdout': '',
                'stderr': '',
                'exit_code': -1
            }

    def execute_powershell(self, script: str) -> Dict[str, Any]:
        """
        Execute PowerShell script

        Args:
            script: PowerShell script content

        Returns:
            Execution result dictionary
        """
        return self.execute_command(script, shell='powershell')

    def upload_file(self, local_path: str, remote_path: str) -> bool:
        """
        Upload file to remote Windows system

        Args:
            local_path: Local file path
            remote_path: Remote file path

        Returns:
            True if successful, False otherwise
        """
        try:
            # Read local file
            with open(local_path, 'rb') as f:
                file_data = f.read()

            # Encode to base64
            encoded_data = base64.b64encode(file_data).decode('utf-8')

            # PowerShell script to decode and write file
            ps_script = f"""
            $bytes = [System.Convert]::FromBase64String("{encoded_data}")
            [System.IO.File]::WriteAllBytes("{remote_path}", $bytes)
            """

            result = self.execute_powershell(ps_script)

            if result.get('success'):
                logger.info(f"✓ Uploaded: {local_path} -> {remote_path}")
                return True
            else:
                logger.error(f"File upload failed: {result.get('stderr')}")
                return False

        except Exception as e:
            logger.error(f"File upload failed: {e}")
            return False

    def download_file(self, remote_path: str, local_path: str) -> bool:
        """
        Download file from remote Windows system

        Args:
            remote_path: Remote file path
            local_path: Local file path

        Returns:
            True if successful, False otherwise
        """
        try:
            # PowerShell script to read and encode file
            ps_script = f"""
            $bytes = [System.IO.File]::ReadAllBytes("{remote_path}")
            [System.Convert]::ToBase64String($bytes)
            """

            result = self.execute_powershell(ps_script)

            if result.get('success'):
                # Decode and write to local file
                encoded_data = result['stdout'].strip()
                file_data = base64.b64decode(encoded_data)

                with open(local_path, 'wb') as f:
                    f.write(file_data)

                logger.info(f"✓ Downloaded: {remote_path} -> {local_path}")
                return True
            else:
                logger.error(f"File download failed: {result.get('stderr')}")
                return False

        except Exception as e:
            logger.error(f"File download failed: {e}")
            return False

    def file_exists(self, remote_path: str) -> bool:
        """
        Check if file exists on remote system

        Args:
            remote_path: Remote file path

        Returns:
            True if file exists, False otherwise
        """
        ps_script = f"Test-Path '{remote_path}'"
        result = self.execute_powershell(ps_script)
        return 'True' in result.get('stdout', '')

    def create_directory(self, remote_path: str) -> bool:
        """
        Create directory on remote system

        Args:
            remote_path: Remote directory path

        Returns:
            True if successful, False otherwise
        """
        ps_script = f"New-Item -ItemType Directory -Path '{remote_path}' -Force"
        result = self.execute_powershell(ps_script)
        return result.get('success', False)

    def get_file_content(self, remote_path: str) -> Optional[str]:
        """
        Get content of remote file

        Args:
            remote_path: Remote file path

        Returns:
            File content or None
        """
        ps_script = f"Get-Content '{remote_path}' -Raw"
        result = self.execute_powershell(ps_script)
        if result.get('success'):
            return result.get('stdout')
        return None

    def write_file_content(self, remote_path: str, content: str) -> bool:
        """
        Write content to remote file

        Args:
            remote_path: Remote file path
            content: Content to write

        Returns:
            True if successful, False otherwise
        """
        # Escape content for PowerShell
        escaped_content = content.replace("'", "''")

        ps_script = f"Set-Content -Path '{remote_path}' -Value '{escaped_content}'"
        result = self.execute_powershell(ps_script)
        return result.get('success', False)

    def execute_script_file(self, script_path: str) -> Dict[str, Any]:
        """
        Execute script file on remote system

        Args:
            script_path: Path to script file on remote system

        Returns:
            Execution result dictionary
        """
        result = self.execute_powershell(f"& '{script_path}'")
        return result

    def get_registry_value(self, key_path: str, value_name: str) -> Optional[str]:
        """
        Get Windows registry value

        Args:
            key_path: Registry key path
            value_name: Value name

        Returns:
            Registry value or None
        """
        ps_script = f"Get-ItemProperty -Path '{key_path}' -Name '{value_name}' | Select-Object -ExpandProperty '{value_name}'"
        result = self.execute_powershell(ps_script)
        if result.get('success'):
            return result.get('stdout', '').strip()
        return None

    def set_registry_value(self, key_path: str, value_name: str, value: str, value_type: str = 'String') -> bool:
        """
        Set Windows registry value

        Args:
            key_path: Registry key path
            value_name: Value name
            value: Value to set
            value_type: Registry value type (String, DWord, etc.)

        Returns:
            True if successful, False otherwise
        """
        ps_script = f"""
        New-ItemProperty -Path '{key_path}' -Name '{value_name}' -Value '{value}' -PropertyType {value_type} -Force
        """
        result = self.execute_powershell(ps_script)
        return result.get('success', False)

    def create_scheduled_task(self, task_name: str, command: str, trigger: str = 'AtLogon') -> bool:
        """
        Create Windows scheduled task

        Args:
            task_name: Task name
            command: Command to execute
            trigger: Task trigger (AtLogon, AtStartup, Daily, etc.)

        Returns:
            True if successful, False otherwise
        """
        ps_script = f"""
        $action = New-ScheduledTaskAction -Execute '{command}'
        $trigger = New-ScheduledTaskTrigger -{trigger}
        Register-ScheduledTask -TaskName '{task_name}' -Action $action -Trigger $trigger -Force
        """
        result = self.execute_powershell(ps_script)
        return result.get('success', False)

    def get_process_list(self) -> List[Dict[str, Any]]:
        """
        Get list of running processes

        Returns:
            List of process dictionaries
        """
        ps_script = "Get-Process | Select-Object Name, Id, CPU, WorkingSet | ConvertTo-Json"
        result = self.execute_powershell(ps_script)

        if result.get('success'):
            import json
            try:
                return json.loads(result['stdout'])
            except:
                return []
        return []

    def disconnect(self):
        """Close WinRM connection"""
        self.session = None
        logger.info(f"WinRM disconnected from {self.hostname}")

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()


def main():
    """Test WinRM handler"""
    # Example usage (requires actual Windows system with WinRM enabled)
    handler = WinRMHandler(
        hostname='192.168.100.20',
        username='Administrator',
        password='Password123!',
        domain='LAB'
    )

    if handler.connect():
        # Execute PowerShell command
        result = handler.execute_powershell('Get-ComputerInfo | Select-Object WindowsVersion')
        print(f"Windows Version: {result['stdout']}")

        # Check file
        exists = handler.file_exists('C:\\Windows\\System32\\cmd.exe')
        print(f"cmd.exe exists: {exists}")

        handler.disconnect()


if __name__ == '__main__':
    main()
