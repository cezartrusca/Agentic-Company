"""
Base Agent class for AI Company
"""

import multiprocessing as mp
import queue
import time
import signal
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from datetime import datetime

from .utils import (
    setup_logging,
    generate_agent_id,
    Message,
    Task,
    TaskStatus,
)


class Agent(ABC):
    """Base class for all agents in the company"""

    def __init__(
        self,
        agent_type: str,
        name: Optional[str] = None,
        manager: Optional[str] = None,
    ):
        self.agent_type = agent_type
        self.agent_id = generate_agent_id(agent_type)
        self.name = name or self.agent_id
        self.manager = manager
        self.status = "idle"
        self.current_task = None

        # Communication queues
        self.inbox = mp.Queue()
        self.outbox = mp.Queue()

        # Process management
        self.process: Optional[mp.Process] = None
        self.should_stop = mp.Event()

        # Logging
        self.logger = setup_logging(self.name)

        # Metrics
        self.tasks_completed = 0
        self.tasks_failed = 0
        self.start_time = None

    def start(self):
        """Start the agent as a subprocess"""
        if self.process and self.process.is_alive():
            self.logger.warning(f"Agent {self.name} is already running")
            return

        self.should_stop.clear()
        self.process = mp.Process(target=self._run, name=self.name)
        self.process.start()
        self.logger.info(f"Agent {self.name} started with PID {self.process.pid}")

    def stop(self):
        """Stop the agent subprocess"""
        if not self.process:
            return

        self.logger.info(f"Stopping agent {self.name}")
        self.should_stop.set()

        # Wait for graceful shutdown
        self.process.join(timeout=5)

        if self.process.is_alive():
            self.logger.warning(f"Agent {self.name} did not stop gracefully, terminating")
            self.process.terminate()
            self.process.join(timeout=2)

        if self.process.is_alive():
            self.logger.error(f"Agent {self.name} did not terminate, killing")
            self.process.kill()
            self.process.join()

        self.logger.info(f"Agent {self.name} stopped")

    def is_alive(self) -> bool:
        """Check if agent process is running"""
        return self.process is not None and self.process.is_alive()

    def send_message(self, message: Message):
        """Send a message to another agent (via outbox)"""
        try:
            self.outbox.put(message, timeout=1)
        except queue.Full:
            self.logger.warning(f"Outbox full, couldn't send message to {message.receiver}")

    def receive_message(self, timeout: float = 0.1) -> Optional[Message]:
        """Receive a message from inbox"""
        try:
            return self.inbox.get(timeout=timeout)
        except queue.Empty:
            return None

    def _run(self):
        """Main run loop for the agent (runs in subprocess)"""
        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGTERM, self._signal_handler)

        self.start_time = time.time()
        self.logger.info(f"{self.name} ({self.agent_type}) is now running")

        try:
            self.on_start()

            while not self.should_stop.is_set():
                # Check for messages
                message = self.receive_message(timeout=0.5)
                if message:
                    self._handle_message(message)

                # Do agent-specific work
                self.work_cycle()

                time.sleep(0.1)  # Prevent CPU spinning

            self.on_stop()

        except Exception as e:
            self.logger.error(f"Error in agent {self.name}: {e}", exc_info=True)
        finally:
            self.logger.info(f"{self.name} shutting down")

    def _signal_handler(self, signum, frame):
        """Handle termination signals"""
        self.logger.info(f"Received signal {signum}, stopping")
        self.should_stop.set()

    def _handle_message(self, message: Message):
        """Handle incoming messages"""
        self.logger.debug(f"Received message from {message.sender}: {message.message_type}")

        if message.message_type == "task_assignment":
            self._handle_task_assignment(message)
        elif message.message_type == "task_result":
            self._handle_task_result(message)
        elif message.message_type == "progress_update":
            self._handle_progress_update(message)
        elif message.message_type == "status_request":
            self._handle_status_request(message)
        else:
            self.handle_custom_message(message)

    def _handle_task_assignment(self, message: Message):
        """Handle task assignment from manager"""
        task = Task.from_dict(message.content)
        self.logger.info(f"Received task: {task.description}")

        task.status = TaskStatus.IN_PROGRESS
        task.started_at = datetime.now().isoformat()
        self.current_task = task
        self.status = "working"

        try:
            result = self.execute_task(task)
            task.result = result
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now().isoformat()
            task.progress = 1.0
            self.tasks_completed += 1
            self.logger.info(f"Task {task.id} completed successfully")

        except Exception as e:
            task.error = str(e)
            task.status = TaskStatus.FAILED
            task.completed_at = datetime.now().isoformat()
            self.tasks_failed += 1
            self.logger.error(f"Task {task.id} failed: {e}")

        finally:
            # Report back to manager
            if self.manager:
                response = Message(
                    sender=self.name,
                    receiver=self.manager,
                    content=task.to_dict(),
                    message_type="task_result",
                    task_id=task.id,
                )
                self.send_message(response)

            self.current_task = None
            self.status = "idle"

    def _handle_task_result(self, message: Message):
        """Handle task result from subordinate"""
        task = Task.from_dict(message.content)
        self.on_subtask_completed(task)

    def _handle_progress_update(self, message: Message):
        """Handle progress update"""
        self.on_progress_update(message.content)

    def _handle_status_request(self, message: Message):
        """Handle status request"""
        status = self.get_status()
        response = Message(
            sender=self.name,
            receiver=message.sender,
            content=status,
            message_type="status_response",
        )
        self.send_message(response)

    def get_status(self) -> Dict[str, Any]:
        """Get current status of the agent"""
        uptime = time.time() - self.start_time if self.start_time else 0
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "type": self.agent_type,
            "status": self.status,
            "current_task": self.current_task.to_dict() if self.current_task else None,
            "tasks_completed": self.tasks_completed,
            "tasks_failed": self.tasks_failed,
            "uptime": uptime,
            "pid": self.process.pid if self.process else None,
        }

    def report_progress(self, progress: float, message: str = ""):
        """Report progress on current task"""
        if not self.current_task:
            return

        self.current_task.progress = progress

        if self.manager:
            msg = Message(
                sender=self.name,
                receiver=self.manager,
                content={
                    "task_id": self.current_task.id,
                    "progress": progress,
                    "message": message,
                },
                message_type="progress_update",
                task_id=self.current_task.id,
            )
            self.send_message(msg)

    # Abstract methods to be implemented by subclasses

    @abstractmethod
    def execute_task(self, task: Task) -> Any:
        """Execute a task and return the result"""
        pass

    def work_cycle(self):
        """Perform one cycle of work (called in main loop)"""
        pass

    def on_start(self):
        """Called when agent starts"""
        pass

    def on_stop(self):
        """Called when agent stops"""
        pass

    def handle_custom_message(self, message: Message):
        """Handle custom message types"""
        pass

    def on_subtask_completed(self, task: Task):
        """Called when a subtask is completed"""
        pass

    def on_progress_update(self, progress_data: Dict):
        """Called when progress update is received"""
        pass

    def __repr__(self):
        return f"{self.agent_type}(name={self.name}, status={self.status})"
