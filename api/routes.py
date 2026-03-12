"""
API Routes for AI Browser Agent
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()

# Models
class TaskRequest(BaseModel):
    """Task request model"""
    description: str
    priority: Optional[str] = "normal"
    metadata: Optional[Dict[str, Any]] = None


class TaskResponse(BaseModel):
    """Task response model"""
    task_id: str
    status: str
    description: str
    created_at: str


class StatusResponse(BaseModel):
    """Status response model"""
    task_id: str
    status: str
    progress: int
    steps_completed: List[int]
    current_step: Optional[str]
    estimated_completion: Optional[str]


class LogEntry(BaseModel):
    """Log entry model"""
    timestamp: str
    level: str
    message: str
    task_id: Optional[str] = None


# In-memory storage (in production, use database)
tasks_db: Dict[str, Dict[str, Any]] = {}
logs_db: List[Dict[str, Any]] = []


@router.post("/task", response_model=TaskResponse)
async def create_task(task_request: TaskRequest, background_tasks: BackgroundTasks):
    """
    Create and execute a new task
    
    Args:
        task_request: Task request data
        background_tasks: FastAPI background tasks
        
    Returns:
        Task response with task_id
    """
    try:
        from agent.planner_agent import planner_agent
        from agent.execution_agent import execution_agent
        
        # Generate task ID
        import uuid
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        
        logger.info(f"Creating task: {task_id}")
        
        # Create task record
        task_record = {
            "task_id": task_id,
            "description": task_request.description,
            "priority": task_request.priority,
            "metadata": task_request.metadata or {},
            "status": "planning",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "progress": 0,
            "steps_completed": [],
            "results": []
        }
        
        tasks_db[task_id] = task_record
        
        # Log task creation
        _add_log("INFO", f"Task created: {task_id}", task_id)
        
        # Add background task for execution
        background_tasks.add_task(_execute_task_background, task_id, task_request.description)
        
        return TaskResponse(
            task_id=task_id,
            status=task_record["status"],
            description=task_record["description"],
            created_at=task_record["created_at"]
        )
        
    except Exception as e:
        logger.error(f"Failed to create task: {str(e)}")
        _add_log("ERROR", f"Task creation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{task_id}", response_model=StatusResponse)
async def get_task_status(task_id: str):
    """
    Get task status
    
    Args:
        task_id: Task ID
        
    Returns:
        Task status information
    """
    try:
        if task_id not in tasks_db:
            raise HTTPException(status_code=404, detail="Task not found")
        
        task = tasks_db[task_id]
        
        return StatusResponse(
            task_id=task_id,
            status=task["status"],
            progress=task["progress"],
            steps_completed=task["steps_completed"],
            current_step=task.get("current_step"),
            estimated_completion=task.get("estimated_completion")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get task status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/logs", response_model=List[LogEntry])
async def get_logs(task_id: Optional[str] = None, limit: int = 100):
    """
    Get execution logs
    
    Args:
        task_id: Optional task ID to filter logs
        limit: Maximum number of logs to return
        
    Returns:
        List of log entries
    """
    try:
        logs = logs_db
        
        if task_id:
            logs = [log for log in logs if log.get("task_id") == task_id]
        
        # Return latest logs
        logs = logs[-limit:]
        
        return [
            LogEntry(
                timestamp=log["timestamp"],
                level=log["level"],
                message=log["message"],
                task_id=log.get("task_id")
            )
            for log in logs
        ]
        
    except Exception as e:
        logger.error(f"Failed to get logs: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tasks")
async def list_tasks(status: Optional[str] = None, limit: int = 50):
    """
    List all tasks
    
    Args:
        status: Optional status filter
        limit: Maximum number of tasks to return
        
    Returns:
        List of tasks
    """
    try:
        tasks = list(tasks_db.values())
        
        if status:
            tasks = [task for task in tasks if task["status"] == status]
        
        # Return latest tasks
        tasks = tasks[-limit:]
        
        return {
            "total": len(tasks_db),
            "count": len(tasks),
            "tasks": tasks
        }
        
    except Exception as e:
        logger.error(f"Failed to list tasks: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/task/{task_id}")
async def get_task_details(task_id: str):
    """
    Get task details
    
    Args:
        task_id: Task ID
        
    Returns:
        Task details
    """
    try:
        if task_id not in tasks_db:
            raise HTTPException(status_code=404, detail="Task not found")
        
        return tasks_db[task_id]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get task details: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Helper functions
def _add_log(level: str, message: str, task_id: Optional[str] = None):
    """Add log entry"""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "level": level,
        "message": message,
        "task_id": task_id
    }
    logs_db.append(log_entry)
    logger.log(
        getattr(logging, level, logging.INFO),
        f"[{task_id or 'SYSTEM'}] {message}"
    )


async def _execute_task_background(task_id: str, description: str):
    """Execute task in background"""
    try:
        from agent.planner_agent import planner_agent
        from agent.execution_agent import execution_agent
        
        task = tasks_db[task_id]
        
        # Update status to analyzing
        task["status"] = "analyzing"
        task["updated_at"] = datetime.now().isoformat()
        _add_log("INFO", "Analyzing task", task_id)
        
        # Analyze task
        task_plan = await planner_agent.analyze_task(description)
        task["plan"] = task_plan
        
        # Update status to executing
        task["status"] = "executing"
        task["updated_at"] = datetime.now().isoformat()
        _add_log("INFO", "Executing task", task_id)
        
        # Execute task
        result = await execution_agent.execute_task(task_plan)
        task["result"] = result
        task["steps_completed"] = result.get("steps_completed", [])
        
        # Update status to completed
        task["status"] = "completed"
        task["progress"] = 100
        task["updated_at"] = datetime.now().isoformat()
        _add_log("INFO", "Task completed successfully", task_id)
        
    except Exception as e:
        logger.error(f"Background task execution failed: {str(e)}")
        task = tasks_db.get(task_id)
        if task:
            task["status"] = "failed"
            task["error"] = str(e)
            task["updated_at"] = datetime.now().isoformat()
        _add_log("ERROR", f"Task execution failed: {str(e)}", task_id)
