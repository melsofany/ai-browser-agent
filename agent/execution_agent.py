"""
Execution Agent for running commands and operations
"""
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime
import asyncio

logger = logging.getLogger(__name__)


class ExecutionAgent:
    """Executes tasks and commands"""
    
    def __init__(self):
        """Initialize Execution Agent"""
        self.execution_history: List[Dict] = []
        self.current_task: Optional[Dict] = None
    
    async def execute_task(self, task_plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a task based on plan
        
        Args:
            task_plan: Task plan from planner agent
            
        Returns:
            Execution result
        """
        try:
            task_id = task_plan.get("task_id")
            logger.info(f"Starting execution of task: {task_id}")
            
            self.current_task = {
                "task_id": task_id,
                "started_at": datetime.now().isoformat(),
                "status": "running",
                "steps_completed": [],
                "results": []
            }
            
            # Execute each step
            steps = task_plan.get("steps", [])
            for step in steps:
                result = await self._execute_step(step)
                self.current_task["steps_completed"].append(step.get("step"))
                self.current_task["results"].append(result)
                
                if not result.get("success"):
                    logger.warning(f"Step {step.get('step')} failed")
                    break
            
            # Mark as completed
            self.current_task["status"] = "completed"
            self.current_task["completed_at"] = datetime.now().isoformat()
            
            # Store in history
            self.execution_history.append(self.current_task)
            
            logger.info(f"Task execution completed: {task_id}")
            return self.current_task
            
        except Exception as e:
            logger.error(f"Task execution failed: {str(e)}")
            if self.current_task:
                self.current_task["status"] = "failed"
                self.current_task["error"] = str(e)
                self.current_task["completed_at"] = datetime.now().isoformat()
                self.execution_history.append(self.current_task)
            
            return {
                "error": str(e),
                "status": "failed"
            }
    
    async def _execute_step(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single step
        
        Args:
            step: Step to execute
            
        Returns:
            Step result
        """
        try:
            action = step.get("action")
            logger.info(f"Executing action: {action}")
            
            # Simulate step execution
            # In production, this would call actual agents
            result = {
                "step": step.get("step"),
                "action": action,
                "success": True,
                "message": f"Step {step.get('step')} completed",
                "timestamp": datetime.now().isoformat()
            }
            
            # Add simulated delay
            await asyncio.sleep(0.5)
            
            return result
            
        except Exception as e:
            logger.error(f"Step execution error: {str(e)}")
            return {
                "step": step.get("step"),
                "action": step.get("action"),
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def execute_command(self, command: str) -> Dict[str, Any]:
        """
        Execute a terminal command
        
        Args:
            command: Command to execute
            
        Returns:
            Command result
        """
        try:
            from system.terminal_controller import terminal_controller
            
            logger.info(f"Executing command: {command}")
            return_code, stdout, stderr = await terminal_controller.execute_command(command)
            
            result = {
                "command": command,
                "return_code": return_code,
                "stdout": stdout,
                "stderr": stderr,
                "success": return_code == 0,
                "timestamp": datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Command execution failed: {str(e)}")
            return {
                "command": command,
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def execute_browser_action(self, action: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a browser action
        
        Args:
            action: Browser action to execute
            **kwargs: Action parameters
            
        Returns:
            Action result
        """
        try:
            from browser.browser_controller import browser_controller
            
            logger.info(f"Executing browser action: {action}")
            
            if action == "navigate":
                success = await browser_controller.navigate(kwargs.get("url", ""))
            elif action == "login":
                success = await browser_controller.login(
                    kwargs.get("username", ""),
                    kwargs.get("password", ""),
                    kwargs.get("login_url", ""),
                    kwargs.get("username_selector", ""),
                    kwargs.get("password_selector", ""),
                    kwargs.get("submit_selector", "")
                )
            elif action == "click":
                success = await browser_controller.click_button(kwargs.get("selector", ""))
            elif action == "fill_form":
                success = await browser_controller.fill_form(kwargs.get("form_data", {}))
            else:
                success = False
            
            result = {
                "action": action,
                "success": success,
                "timestamp": datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Browser action failed: {str(e)}")
            return {
                "action": action,
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_execution_history(self, limit: int = 50) -> List[Dict]:
        """Get execution history"""
        return self.execution_history[-limit:]
    
    def get_current_status(self) -> Dict[str, Any]:
        """Get current execution status"""
        if self.current_task:
            return self.current_task
        return {"status": "idle"}


# Global instance
execution_agent = ExecutionAgent()
