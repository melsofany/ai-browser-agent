"""
Terminal Controller for executing system commands
"""
import subprocess
import os
import asyncio
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class TerminalController:
    """Handles terminal command execution and management"""
    
    def __init__(self, timeout: int = 300):
        """
        Initialize Terminal Controller
        
        Args:
            timeout: Command execution timeout in seconds
        """
        self.timeout = timeout
        self.command_history: List[Dict] = []
    
    async def execute_command(
        self,
        command: str,
        cwd: Optional[str] = None,
        env: Optional[Dict] = None
    ) -> Tuple[int, str, str]:
        """
        Execute a terminal command asynchronously
        
        Args:
            command: Command to execute
            cwd: Working directory
            env: Environment variables
            
        Returns:
            Tuple of (return_code, stdout, stderr)
        """
        try:
            # Prepare environment
            cmd_env = os.environ.copy()
            if env:
                cmd_env.update(env)
            
            # Execute command
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
                env=cmd_env
            )
            
            # Wait for completion with timeout
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                raise TimeoutError(f"Command timed out after {self.timeout} seconds")
            
            # Decode output
            stdout_str = stdout.decode('utf-8', errors='ignore')
            stderr_str = stderr.decode('utf-8', errors='ignore')
            
            # Log command execution
            self._log_command(command, process.returncode, stdout_str, stderr_str)
            
            return process.returncode, stdout_str, stderr_str
            
        except Exception as e:
            logger.error(f"Command execution error: {str(e)}")
            self._log_command(command, -1, "", str(e))
            raise
    
    async def execute_python_code(self, code: str) -> Tuple[int, str, str]:
        """
        Execute Python code
        
        Args:
            code: Python code to execute
            
        Returns:
            Tuple of (return_code, stdout, stderr)
        """
        # Create temporary Python file
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            return_code, stdout, stderr = await self.execute_command(f"python3 {temp_file}")
            return return_code, stdout, stderr
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file):
                os.remove(temp_file)
    
    async def install_package(self, package_name: str) -> Tuple[int, str, str]:
        """
        Install a Python package using pip
        
        Args:
            package_name: Package name to install
            
        Returns:
            Tuple of (return_code, stdout, stderr)
        """
        command = f"pip install {package_name}"
        return await self.execute_command(command)
    
    def _log_command(self, command: str, return_code: int, stdout: str, stderr: str):
        """Log command execution"""
        self.command_history.append({
            "timestamp": datetime.now().isoformat(),
            "command": command,
            "return_code": return_code,
            "stdout": stdout[:500],  # Limit output size
            "stderr": stderr[:500]
        })
    
    def get_history(self, limit: int = 50) -> List[Dict]:
        """Get command execution history"""
        return self.command_history[-limit:]
    
    def clear_history(self):
        """Clear command history"""
        self.command_history = []


# Global instance
terminal_controller = TerminalController()
