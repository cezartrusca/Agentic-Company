"""
CEO Agent - Top-level planning and delegation
"""

import time
from typing import Any, Dict, List
from ..core import Agent, Task, TaskStatus, TaskPriority, Message


class CEOAgent(Agent):
    """
    CEO Agent: Top-level orchestrator
    - Receives high-level tasks
    - Creates strategic plans
    - Delegates to department heads
    - Monitors overall progress
    """

    def __init__(self, name: str = "CEO"):
        super().__init__(agent_type="CEO", name=name)
        self.subordinates: Dict[str, Agent] = {}
        self.active_tasks: Dict[str, Task] = {}
        self.task_assignments: Dict[str, List[str]] = {}  # task_id -> [agent_names]

    def execute_task(self, task: Task) -> Any:
        """
        Execute a high-level task by breaking it down and delegating
        """
        self.logger.info(f"CEO analyzing task: {task.description}")
        self.report_progress(0.1, "Analyzing task requirements")

        # Analyze and create plan
        plan = self._create_strategic_plan(task)
        self.report_progress(0.3, "Strategic plan created")

        # Break down into subtasks
        subtasks = self._break_down_task(task, plan)
        self.report_progress(0.4, f"Created {len(subtasks)} subtasks")

        # Delegate subtasks
        self._delegate_subtasks(task, subtasks)
        self.report_progress(0.5, "Subtasks delegated")

        # Monitor progress
        result = self._monitor_and_coordinate(task, subtasks)
        self.report_progress(1.0, "Task completed")

        return result

    def _create_strategic_plan(self, task: Task) -> Dict[str, Any]:
        """Create a strategic plan for the task"""
        plan = {
            "objective": task.description,
            "approach": "multi-phase delegation",
            "departments": [],
            "estimated_phases": 3,
        }

        # Determine which departments are needed based on task type
        task_lower = task.description.lower()

        if any(kw in task_lower for kw in ["code", "develop", "program", "implement", "build"]):
            plan["departments"].append("engineering")

        if any(kw in task_lower for kw in ["research", "analyze", "study", "investigate"]):
            plan["departments"].append("research")

        if any(kw in task_lower for kw in ["write", "document", "report"]):
            plan["departments"].append("documentation")

        if any(kw in task_lower for kw in ["test", "qa", "quality"]):
            plan["departments"].append("quality_assurance")

        # Default to engineering if no specific department identified
        if not plan["departments"]:
            plan["departments"].append("engineering")

        self.logger.info(f"Strategic plan: {plan}")
        return plan

    def _break_down_task(self, parent_task: Task, plan: Dict) -> List[Task]:
        """Break down the parent task into subtasks"""
        subtasks = []

        departments = plan["departments"]

        # Create specific subtasks based on departments involved
        if "research" in departments:
            subtasks.append(Task(
                description=f"Research and gather information for: {parent_task.description}",
                task_type="research",
                priority=TaskPriority.HIGH,
                parent_task_id=parent_task.id,
                metadata={"phase": 1, "department": "research"}
            ))

        if "engineering" in departments:
            subtasks.append(Task(
                description=f"Develop solution for: {parent_task.description}",
                task_type="development",
                priority=TaskPriority.HIGH,
                parent_task_id=parent_task.id,
                metadata={"phase": 2, "department": "engineering"}
            ))

        if "quality_assurance" in departments:
            subtasks.append(Task(
                description=f"Test and validate: {parent_task.description}",
                task_type="testing",
                priority=TaskPriority.MEDIUM,
                parent_task_id=parent_task.id,
                metadata={"phase": 3, "department": "quality_assurance"}
            ))

        if "documentation" in departments:
            subtasks.append(Task(
                description=f"Document results for: {parent_task.description}",
                task_type="documentation",
                priority=TaskPriority.MEDIUM,
                parent_task_id=parent_task.id,
                metadata={"phase": 3, "department": "documentation"}
            ))

        parent_task.subtasks = [t.id for t in subtasks]
        return subtasks

    def _delegate_subtasks(self, parent_task: Task, subtasks: List[Task]):
        """Delegate subtasks to appropriate managers"""
        self.task_assignments[parent_task.id] = []

        for subtask in subtasks:
            # Determine which manager should handle this subtask
            manager = self._select_manager(subtask)

            if manager:
                subtask.assigned_to = manager
                message = Message(
                    sender=self.name,
                    receiver=manager,
                    content=subtask.to_dict(),
                    message_type="task_assignment",
                    task_id=subtask.id,
                )
                self.send_message(message)
                self.active_tasks[subtask.id] = subtask
                self.task_assignments[parent_task.id].append(manager)
                self.logger.info(f"Delegated subtask {subtask.id} to {manager}")
            else:
                self.logger.warning(f"No manager found for subtask: {subtask.description}")

    def _select_manager(self, task: Task) -> str:
        """Select the appropriate manager for a task"""
        department = task.metadata.get("department", "")

        # Map departments to manager types
        manager_mapping = {
            "research": "ResearchDirector",
            "engineering": "ProjectManager",
            "quality_assurance": "ProjectManager",
            "documentation": "ProjectManager",
        }

        return manager_mapping.get(department, "ProjectManager")

    def _monitor_and_coordinate(self, parent_task: Task, subtasks: List[Task]) -> Dict[str, Any]:
        """Monitor subtask progress and coordinate"""
        completed = {}
        total = len(subtasks)

        # Wait for all subtasks to complete
        while len(completed) < total:
            # Check messages for task results
            message = self.receive_message(timeout=1.0)
            if message and message.message_type == "task_result":
                task_data = message.content
                task_id = task_data["id"]

                if task_id in self.active_tasks:
                    completed[task_id] = task_data
                    progress = len(completed) / total
                    self.report_progress(
                        0.5 + (progress * 0.5),
                        f"Completed {len(completed)}/{total} subtasks"
                    )
                    self.logger.info(f"Subtask {task_id} completed")

            time.sleep(0.5)

        # Compile results
        result = {
            "parent_task_id": parent_task.id,
            "subtasks_completed": total,
            "results": completed,
            "status": "success",
        }

        return result

    def on_subtask_completed(self, task: Task):
        """Handle completed subtask"""
        self.logger.info(f"Subtask completed: {task.id} - {task.status.value}")

    def on_progress_update(self, progress_data: Dict):
        """Handle progress updates from subordinates"""
        task_id = progress_data.get("task_id")
        progress = progress_data.get("progress", 0)
        message = progress_data.get("message", "")
        self.logger.debug(f"Progress update for {task_id}: {progress:.0%} - {message}")

    def register_subordinate(self, agent: Agent):
        """Register a subordinate agent"""
        self.subordinates[agent.name] = agent
        self.logger.info(f"Registered subordinate: {agent.name}")
