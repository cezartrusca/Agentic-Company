"""
Task Manager - Central task queue and routing system
"""

import multiprocessing as mp
import threading
import time
from typing import Dict, List, Optional
from queue import Queue, Empty

from .utils import Task, Message, setup_logging, TaskStatus


class TaskManager:
    """
    Central task management system
    - Routes messages between agents
    - Manages task queues
    - Tracks task status
    """

    def __init__(self):
        self.logger = setup_logging("TaskManager")

        # Task tracking
        self.tasks: Dict[str, Task] = {}
        self.task_status: Dict[str, TaskStatus] = {}

        # Agent registry
        self.agents: Dict[str, any] = {}

        # Message routing
        self.message_queue = Queue()
        self.running = False
        self.router_thread: Optional[threading.Thread] = None

    def register_agent(self, agent_name: str, agent):
        """Register an agent with the task manager"""
        self.agents[agent_name] = agent
        self.logger.info(f"Registered agent: {agent_name}")

    def submit_task(self, task: Task, target_agent: str) -> str:
        """Submit a task to a specific agent"""
        self.tasks[task.id] = task
        self.task_status[task.id] = TaskStatus.PENDING

        # Send task to agent
        message = Message(
            sender="TaskManager",
            receiver=target_agent,
            content=task.to_dict(),
            message_type="task_assignment",
            task_id=task.id,
        )

        self._route_message(message)
        self.logger.info(f"Submitted task {task.id} to {target_agent}")

        return task.id

    def start_routing(self):
        """Start the message routing system"""
        if self.running:
            return

        self.running = True
        self.router_thread = threading.Thread(target=self._message_router, daemon=True)
        self.router_thread.start()
        self.logger.info("Message routing started")

    def stop_routing(self):
        """Stop the message routing system"""
        self.running = False
        if self.router_thread:
            self.router_thread.join(timeout=2)
        self.logger.info("Message routing stopped")

    def _message_router(self):
        """Route messages between agents"""
        while self.running:
            # Collect messages from all agents' outboxes
            for agent_name, agent in self.agents.items():
                try:
                    message = agent.outbox.get_nowait()
                    self._route_message(message)
                except:
                    pass

            time.sleep(0.1)

    def _route_message(self, message: Message):
        """Route a message to the appropriate agent"""
        receiver = message.receiver

        if receiver in self.agents:
            agent = self.agents[receiver]
            try:
                agent.inbox.put(message, timeout=1)
                self.logger.debug(f"Routed message from {message.sender} to {receiver}")
            except:
                self.logger.warning(f"Failed to deliver message to {receiver}")
        else:
            self.logger.warning(f"Unknown receiver: {receiver}")

    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """Get the status of a task"""
        return self.task_status.get(task_id)

    def get_task(self, task_id: str) -> Optional[Task]:
        """Get task by ID"""
        return self.tasks.get(task_id)

    def update_task_status(self, task_id: str, status: TaskStatus):
        """Update task status"""
        if task_id in self.tasks:
            self.task_status[task_id] = status
            self.tasks[task_id].status = status
