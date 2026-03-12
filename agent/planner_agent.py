"""
Planner Agent for task analysis and planning
"""
from typing import List, Dict, Any, Optional
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class PlannerAgent:
    """Analyzes tasks and breaks them into executable steps"""
    
    def __init__(self, model: str = "gpt-4"):
        """
        Initialize Planner Agent
        
        Args:
            model: LLM model to use
        """
        self.model = model
        self.task_history: List[Dict] = []
    
    async def analyze_task(self, task_description: str) -> Dict[str, Any]:
        """
        Analyze a task and create execution plan
        
        Args:
            task_description: Description of the task
            
        Returns:
            Dictionary with task analysis and steps
        """
        try:
            logger.info(f"Analyzing task: {task_description}")
            
            # Create task plan
            plan = {
                "task_id": self._generate_task_id(),
                "description": task_description,
                "created_at": datetime.now().isoformat(),
                "status": "planned",
                "steps": await self._break_down_task(task_description),
                "estimated_duration": self._estimate_duration(task_description),
                "required_tools": self._identify_required_tools(task_description)
            }
            
            # Store in history
            self.task_history.append(plan)
            
            logger.info(f"Task plan created: {plan['task_id']}")
            return plan
            
        except Exception as e:
            logger.error(f"Failed to analyze task: {str(e)}")
            return {
                "error": str(e),
                "status": "failed"
            }
    
    async def _break_down_task(self, task_description: str) -> List[Dict]:
        """
        Break down task into steps
        
        Args:
            task_description: Task description
            
        Returns:
            List of execution steps
        """
        # Simple task breakdown logic
        # In production, this would use LLM
        steps = []
        
        # Identify task type
        task_lower = task_description.lower()
        
        if "browser" in task_lower or "website" in task_lower or "web" in task_lower:
            steps = [
                {"step": 1, "action": "start_browser", "description": "Start browser instance"},
                {"step": 2, "action": "navigate", "description": "Navigate to website"},
                {"step": 3, "action": "interact", "description": "Interact with page"},
                {"step": 4, "action": "extract_data", "description": "Extract required data"}
            ]
        elif "file" in task_lower or "code" in task_lower:
            steps = [
                {"step": 1, "action": "create_file", "description": "Create or edit file"},
                {"step": 2, "action": "write_code", "description": "Write code"},
                {"step": 3, "action": "test", "description": "Test code"}
            ]
        elif "command" in task_lower or "terminal" in task_lower:
            steps = [
                {"step": 1, "action": "execute_command", "description": "Execute terminal command"},
                {"step": 2, "action": "capture_output", "description": "Capture command output"}
            ]
        else:
            steps = [
                {"step": 1, "action": "analyze", "description": "Analyze task requirements"},
                {"step": 2, "action": "execute", "description": "Execute task"},
                {"step": 3, "action": "verify", "description": "Verify results"}
            ]
        
        return steps
    
    def _estimate_duration(self, task_description: str) -> int:
        """
        Estimate task duration in seconds
        
        Args:
            task_description: Task description
            
        Returns:
            Estimated duration in seconds
        """
        # Simple estimation logic
        base_time = 30
        
        if len(task_description) > 100:
            base_time += 60
        
        if any(word in task_description.lower() for word in ["complex", "multiple", "several"]):
            base_time += 120
        
        return base_time
    
    def _identify_required_tools(self, task_description: str) -> List[str]:
        """
        Identify required tools for task
        
        Args:
            task_description: Task description
            
        Returns:
            List of required tools
        """
        tools = []
        task_lower = task_description.lower()
        
        if any(word in task_lower for word in ["browser", "website", "web", "login", "click", "form"]):
            tools.append("browser_controller")
        
        if any(word in task_lower for word in ["file", "code", "edit", "create", "write"]):
            tools.append("file_controller")
        
        if any(word in task_lower for word in ["command", "terminal", "execute", "install", "run"]):
            tools.append("terminal_controller")
        
        if not tools:
            tools.append("executor")
        
        return tools
    
    def _generate_task_id(self) -> str:
        """Generate unique task ID"""
        import uuid
        return f"task_{uuid.uuid4().hex[:8]}"
    
    def get_task_history(self, limit: int = 50) -> List[Dict]:
        """Get task history"""
        return self.task_history[-limit:]
    
    def get_task_by_id(self, task_id: str) -> Optional[Dict]:
        """Get task by ID"""
        for task in self.task_history:
            if task.get("task_id") == task_id:
                return task
        return None
    
    def update_task_status(self, task_id: str, status: str) -> bool:
        """Update task status"""
        task = self.get_task_by_id(task_id)
        if task:
            task["status"] = status
            task["updated_at"] = datetime.now().isoformat()
            return True
        return False


# Global instance
planner_agent = PlannerAgent()
