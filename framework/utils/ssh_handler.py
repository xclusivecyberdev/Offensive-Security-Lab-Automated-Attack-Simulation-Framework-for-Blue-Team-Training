"""
SSH Handler - Execute commands on remote Linux/Unix systems via SSH
"""

import paramiko
import logging
from typing import Dict, Any, Optional, List
import time
from pathlib import Path
import io

logger = logging.getLogger(__name__)


class SSHHandler:
    """
    Handle SSH connections and command execution
    """

    def __init__(self, hostname: str, username: str, password: str = None,
                 key_file: str = None, port: int = 22, timeout: int = 30):
        """
        Initialize SSH handler

        Args:
            hostname: Target hostname or IP
            username: SSH username
            password: SSH password (optional if using key)
            key_file: Path to SSH private key (optional)
            port: SSH port (default 22)
            timeout: Connection timeout in seconds
        """
        self.hostname = hostname
        self.username = username
        self.password = password
        self.key_file = key_file
        self.port = port
        self.timeout = timeout

        self.client = None
        self.sftp = None

    def connect(self) -> bool:
        """
        Establish SSH connection

        Returns:
            True if successful, False otherwise
        """
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            # Load key if provided
            pkey = None
            if self.key_file:
                key_path = Path(self.key_file).expanduser()
                try:
                    pkey = paramiko.RSAKey.from_private_key_file(str(key_path))
                except paramiko.ssh_exception.SSHException:
                    try:
                        pkey = paramiko.Ed25519Key.from_private_key_file(str(key_path))
                    except paramiko.ssh_exception.SSHException:
                        pkey = paramiko.ECDSAKey.from_private_key_file(str(key_path))

            # Connect
            self.client.connect(
                hostname=self.hostname,
                port=self.port,
                username=self.username,
                password=self.password,
                pkey=pkey,
                timeout=self.timeout,
                allow_agent=False,
                look_for_keys=False
            )

            logger.info(f"✓ SSH connected to {self.hostname}:{self.port}")
            return True

        except Exception as e:
            logger.error(f"SSH connection failed to {self.hostname}: {e}")
            return False

    def execute_command(self, command: str, timeout: int = 60) -> Dict[str, Any]:
        """
        Execute command on remote system

        Args:
            command: Command to execute
            timeout: Command timeout in seconds

        Returns:
            Dictionary with stdout, stderr, exit_code
        """
        if not self.client:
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

            stdin, stdout, stderr = self.client.exec_command(
                command,
                timeout=timeout,
                get_pty=True  # Get pseudo-terminal for better output
            )

            # Read output
            stdout_data = stdout.read().decode('utf-8', errors='ignore')
            stderr_data = stderr.read().decode('utf-8', errors='ignore')
            exit_code = stdout.channel.recv_exit_status()

            logger.debug(f"Command exit code: {exit_code}")

            return {
                'success': exit_code == 0,
                'stdout': stdout_data,
                'stderr': stderr_data,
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

    def upload_file(self, local_path: str, remote_path: str) -> bool:
        """
        Upload file to remote system

        Args:
            local_path: Local file path
            remote_path: Remote file path

        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            if not self.connect():
                return False

        try:
            if not self.sftp:
                self.sftp = self.client.open_sftp()

            self.sftp.put(local_path, remote_path)
            logger.info(f"✓ Uploaded: {local_path} -> {remote_path}")
            return True

        except Exception as e:
            logger.error(f"File upload failed: {e}")
            return False

    def download_file(self, remote_path: str, local_path: str) -> bool:
        """
        Download file from remote system

        Args:
            remote_path: Remote file path
            local_path: Local file path

        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            if not self.connect():
                return False

        try:
            if not self.sftp:
                self.sftp = self.client.open_sftp()

            self.sftp.get(remote_path, local_path)
            logger.info(f"✓ Downloaded: {remote_path} -> {local_path}")
            return True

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
        result = self.execute_command(f"test -f {remote_path} && echo 'exists'")
        return 'exists' in result.get('stdout', '')

    def create_directory(self, remote_path: str) -> bool:
        """
        Create directory on remote system

        Args:
            remote_path: Remote directory path

        Returns:
            True if successful, False otherwise
        """
        result = self.execute_command(f"mkdir -p {remote_path}")
        return result.get('success', False)

    def get_file_content(self, remote_path: str) -> Optional[str]:
        """
        Get content of remote file

        Args:
            remote_path: Remote file path

        Returns:
            File content or None
        """
        result = self.execute_command(f"cat {remote_path}")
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
        # Escape content for shell
        escaped_content = content.replace("'", "'\\''")

        command = f"cat > {remote_path} << 'EOFMARKER'\n{content}\nEOFMARKER"
        result = self.execute_command(command)
        return result.get('success', False)

    def execute_script(self, script_content: str, interpreter: str = 'bash') -> Dict[str, Any]:
        """
        Execute script on remote system

        Args:
            script_content: Script content
            interpreter: Script interpreter (bash, python, etc.)

        Returns:
            Execution result dictionary
        """
        # Create temporary script file
        import hashlib
        script_hash = hashlib.md5(script_content.encode()).hexdigest()[:8]
        tmp_script = f"/tmp/attack_script_{script_hash}.sh"

        # Upload script
        if not self.write_file_content(tmp_script, script_content):
            return {
                'success': False,
                'error': 'Failed to upload script'
            }

        # Make executable
        self.execute_command(f"chmod +x {tmp_script}")

        # Execute
        result = self.execute_command(f"{interpreter} {tmp_script}")

        # Cleanup
        self.execute_command(f"rm -f {tmp_script}")

        return result

    def disconnect(self):
        """Close SSH connection"""
        if self.sftp:
            self.sftp.close()
            self.sftp = None

        if self.client:
            self.client.close()
            self.client = None
            logger.info(f"SSH disconnected from {self.hostname}")

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()


def main():
    """Test SSH handler"""
    # Example usage (requires actual SSH server)
    handler = SSHHandler(
        hostname='192.168.100.10',
        username='testuser',
        password='testpass'
    )

    if handler.connect():
        # Execute command
        result = handler.execute_command('uname -a')
        print(f"OS: {result['stdout']}")

        # Check file
        exists = handler.file_exists('/etc/passwd')
        print(f"/etc/passwd exists: {exists}")

        handler.disconnect()


if __name__ == '__main__':
    main()
