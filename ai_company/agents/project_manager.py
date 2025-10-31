"""
Project Manager Agent - Coordinates development tasks
"""

import time
from typing import Any, Dict, List
from ..core import Agent, Task, TaskStatus, TaskPriority, Message


class ProjectManagerAgent(Agent):
    """
    Project Manager: Coordinates development and implementation
    - Breaks down development tasks
    - Manages developers, testers, and writers
    - Tracks project progress
    - Reports to CEO
    """

    def __init__(self, name: str = "ProjectManager", manager: str = "CEO"):
        super().__init__(agent_type="ProjectManager", name=name, manager=manager)
        self.team: Dict[str, str] = {}  # agent_name -> agent_type
        self.active_subtasks: Dict[str, Task] = {}
        self.available_workers: Dict[str, List[str]] = {
            "Developer": [],
            "QATester": [],
            "Writer": [],
        }

    def execute_task(self, task: Task) -> Any:
        """Execute project management task"""
        self.logger.info(f"PM managing task: {task.description}")
        self.report_progress(0.1, "Planning project phases")

        # Create project plan
        subtasks = self._plan_project(task)
        self.report_progress(0.3, f"Created {len(subtasks)} work items")

        # Assign work to team members
        self._assign_work(task, subtasks)
        self.report_progress(0.4, "Work assigned to team")

        # Monitor execution
        result = self._monitor_execution(task, subtasks)
        self.report_progress(1.0, "Project completed")

        return result

    def _plan_project(self, task: Task) -> List[Task]:
        """Create detailed project plan"""
        subtasks = []

        task_type = task.task_type
        description = task.description.lower()

        # For development tasks
        if task_type in ["development", "engineering"]:
            # Design phase
            subtasks.append(Task(
                description=f"Design architecture for: {task.description}",
                task_type="design",
                priority=TaskPriority.HIGH,
                parent_task_id=task.id,
                metadata={"phase": "design", "assigned_role": "Developer"}
            ))

            # Implementation phase
            subtasks.append(Task(
                description=f"Implement: {task.description}",
                task_type="coding",
                priority=TaskPriority.HIGH,
                parent_task_id=task.id,
                metadata={"phase": "implementation", "assigned_role": "Developer"}
            ))

            # Testing phase
            subtasks.append(Task(
                description=f"Test implementation: {task.description}",
                task_type="testing",
                priority=TaskPriority.MEDIUM,
                parent_task_id=task.id,
                metadata={"phase": "testing", "assigned_role": "QATester"}
            ))

        # For testing tasks
        elif task_type == "testing":
            subtasks.append(Task(
                description=f"Execute tests for: {task.description}",
                task_type="testing",
                priority=task.priority,
                parent_task_id=task.id,
                metadata={"assigned_role": "QATester"}
            ))

        # For documentation tasks
        elif task_type == "documentation":
            subtasks.append(Task(
                description=f"Write documentation: {task.description}",
                task_type="writing",
                priority=task.priority,
                parent_task_id=task.id,
                metadata={"assigned_role": "Writer"}
            ))

        else:
            # Generic task breakdown
            subtasks.append(Task(
                description=task.description,
                task_type="general",
                priority=task.priority,
                parent_task_id=task.id,
                metadata={"assigned_role": "Developer"}
            ))

        return subtasks

    def _assign_work(self, parent_task: Task, subtasks: List[Task]):
        """Assign work to team members"""
        for subtask in subtasks:
            assigned_role = subtask.metadata.get("assigned_role", "Developer")

            # Select an available worker
            worker = self._select_worker(assigned_role)

            if worker:
                subtask.assigned_to = worker
                message = Message(
                    sender=self.name,
                    receiver=worker,
                    content=subtask.to_dict(),
                    message_type="task_assignment",
                    task_id=subtask.id,
                )
                self.send_message(message)
                self.active_subtasks[subtask.id] = subtask
                self.logger.info(f"Assigned {subtask.id} to {worker}")
            else:
                self.logger.warning(f"No available {assigned_role} for task {subtask.id}")

    def _select_worker(self, role: str) -> str:
        """Select a worker of the specified role"""
        # For now, use a simple naming scheme
        # In a full implementation, this would track actual available workers
        worker_mapping = {
            "Developer": "Developer_001",
            "QATester": "QATester_001",
            "Writer": "Writer_001",
        }
        return worker_mapping.get(role, "Developer_001")

    def _monitor_execution(self, parent_task: Task, subtasks: List[Task]) -> Dict[str, Any]:
        """Monitor task execution"""
        completed = {}
        total = len(subtasks)

        while len(completed) < total:
            message = self.receive_message(timeout=1.0)
            if message and message.message_type == "task_result":
                task_data = message.content
                task_id = task_data["id"]

                if task_id in self.active_subtasks:
                    completed[task_id] = task_data
                    progress = len(completed) / total
                    self.report_progress(
                        0.4 + (progress * 0.6),
                        f"Completed {len(completed)}/{total} items"
                    )

            time.sleep(0.3)

        result = {
            "parent_task_id": parent_task.id,
            "items_completed": total,
            "results": completed,
            "status": "success",
        }

        return result

    def register_worker(self, worker_name: str, worker_type: str):
        """Register a team member"""
        self.team[worker_name] = worker_type
        if worker_type in self.available_workers:
            self.available_workers[worker_type].append(worker_name)
        self.logger.info(f"Registered team member: {worker_name} ({worker_type})")
