"""
Utility functions for AI Company
"""

import logging
import os
import json
import uuid
from datetime import datetime
from typing import Any, Dict, Optional
from enum import Enum


class TaskStatus(Enum):
    """Task status enumeration"""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    """Task priority levels"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


def setup_logging(name: str, log_dir: str = "logs") -> logging.Logger:
    """Set up logging for an agent or component"""
    os.makedirs(log_dir, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # File handler
    log_file = os.path.join(log_dir, f"{name}.log")
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)

    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


def generate_task_id() -> str:
    """Generate a unique task ID"""
    return f"task_{uuid.uuid4().hex[:8]}"


def generate_agent_id(agent_type: str) -> str:
    """Generate a unique agent ID"""
    return f"{agent_type}_{uuid.uuid4().hex[:6]}"


class Message:
    """Message object for inter-agent communication"""

    def __init__(
        self,
        sender: str,
        receiver: str,
        content: Any,
        message_type: str = "info",
        task_id: Optional[str] = None,
    ):
        self.id = uuid.uuid4().hex
        self.sender = sender
        self.receiver = receiver
        self.content = content
        self.message_type = message_type
        self.task_id = task_id
        self.timestamp = datetime.now().isoformat()

    def to_dict(self) -> Dict:
        """Convert message to dictionary"""
        return {
            "id": self.id,
            "sender": self.sender,
            "receiver": self.receiver,
            "content": self.content,
            "message_type": self.message_type,
            "task_id": self.task_id,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Message':
        """Create message from dictionary"""
        msg = cls(
            sender=data["sender"],
            receiver=data["receiver"],
            content=data["content"],
            message_type=data.get("message_type", "info"),
            task_id=data.get("task_id"),
        )
        msg.id = data["id"]
        msg.timestamp = data["timestamp"]
        return msg


class Task:
    """Task object representing work to be done"""

    def __init__(
        self,
        description: str,
        task_type: str,
        priority: TaskPriority = TaskPriority.MEDIUM,
        assigned_to: Optional[str] = None,
        parent_task_id: Optional[str] = None,
        metadata: Optional[Dict] = None,
    ):
        self.id = generate_task_id()
        self.description = description
        self.task_type = task_type
        self.priority = priority
        self.status = TaskStatus.PENDING
        self.assigned_to = assigned_to
        self.parent_task_id = parent_task_id
        self.subtasks = []
        self.result = None
        self.error = None
        self.progress = 0.0
        self.created_at = datetime.now().isoformat()
        self.started_at = None
        self.completed_at = None
        self.metadata = metadata or {}

    def to_dict(self) -> Dict:
        """Convert task to dictionary"""
        return {
            "id": self.id,
            "description": self.description,
            "task_type": self.task_type,
            "priority": self.priority.value,
            "status": self.status.value,
            "assigned_to": self.assigned_to,
            "parent_task_id": self.parent_task_id,
            "subtasks": self.subtasks,
            "result": self.result,
            "error": self.error,
            "progress": self.progress,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Task':
        """Create task from dictionary"""
        task = cls(
            description=data["description"],
            task_type=data["task_type"],
            priority=TaskPriority(data.get("priority", TaskPriority.MEDIUM.value)),
            assigned_to=data.get("assigned_to"),
            parent_task_id=data.get("parent_task_id"),
            metadata=data.get("metadata", {}),
        )
        task.id = data["id"]
        task.status = TaskStatus(data["status"])
        task.subtasks = data.get("subtasks", [])
        task.result = data.get("result")
        task.error = data.get("error")
        task.progress = data.get("progress", 0.0)
        task.created_at = data["created_at"]
        task.started_at = data.get("started_at")
        task.completed_at = data.get("completed_at")
        return task


def format_progress_bar(progress: float, width: int = 30) -> str:
    """Format a progress bar string"""
    filled = int(width * progress)
    bar = "█" * filled + "░" * (width - filled)
    percentage = int(progress * 100)
    return f"[{bar}] {percentage}%"
