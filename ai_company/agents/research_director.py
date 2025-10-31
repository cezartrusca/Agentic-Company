"""
Research Director Agent - Oversees research and analysis
"""

import time
from typing import Any, Dict, List
from ..core import Agent, Task, TaskStatus, TaskPriority, Message


class ResearchDirectorAgent(Agent):
    """
    Research Director: Manages research and analysis tasks
    - Coordinates research efforts
    - Manages researchers and analysts
    - Synthesizes findings
    - Reports to CEO
    """

    def __init__(self, name: str = "ResearchDirector", manager: str = "CEO"):
        super().__init__(agent_type="ResearchDirector", name=name, manager=manager)
        self.active_research: Dict[str, Task] = {}
        self.findings: Dict[str, Any] = {}

    def execute_task(self, task: Task) -> Any:
        """Execute research coordination task"""
        self.logger.info(f"Research Director managing: {task.description}")
        self.report_progress(0.1, "Defining research scope")

        # Define research plan
        research_tasks = self._create_research_plan(task)
        self.report_progress(0.3, f"Created {len(research_tasks)} research tasks")

        # Delegate research
        self._delegate_research(task, research_tasks)
        self.report_progress(0.4, "Research delegated")

        # Collect and synthesize findings
        result = self._collect_findings(task, research_tasks)
        self.report_progress(1.0, "Research completed")

        return result

    def _create_research_plan(self, task: Task) -> List[Task]:
        """Create research plan"""
        research_tasks = []

        # Information gathering phase
        research_tasks.append(Task(
            description=f"Gather information on: {task.description}",
            task_type="information_gathering",
            priority=TaskPriority.HIGH,
            parent_task_id=task.id,
            metadata={"phase": "gathering", "assigned_role": "Researcher"}
        ))

        # Analysis phase
        research_tasks.append(Task(
            description=f"Analyze data for: {task.description}",
            task_type="analysis",
            priority=TaskPriority.HIGH,
            parent_task_id=task.id,
            metadata={"phase": "analysis", "assigned_role": "Analyst"}
        ))

        return research_tasks

    def _delegate_research(self, parent_task: Task, research_tasks: List[Task]):
        """Delegate research to team"""
        for subtask in research_tasks:
            assigned_role = subtask.metadata.get("assigned_role")
            worker = "Researcher_001" if assigned_role == "Researcher" else "Analyst_001"

            subtask.assigned_to = worker
            message = Message(
                sender=self.name,
                receiver=worker,
                content=subtask.to_dict(),
                message_type="task_assignment",
                task_id=subtask.id,
            )
            self.send_message(message)
            self.active_research[subtask.id] = subtask
            self.logger.info(f"Delegated research task {subtask.id} to {worker}")

    def _collect_findings(self, parent_task: Task, research_tasks: List[Task]) -> Dict[str, Any]:
        """Collect research findings"""
        findings = {}
        total = len(research_tasks)

        while len(findings) < total:
            message = self.receive_message(timeout=1.0)
            if message and message.message_type == "task_result":
                task_data = message.content
                task_id = task_data["id"]

                if task_id in self.active_research:
                    findings[task_id] = task_data
                    progress = len(findings) / total
                    self.report_progress(
                        0.4 + (progress * 0.6),
                        f"Collected {len(findings)}/{total} findings"
                    )

            time.sleep(0.3)

        # Synthesize findings
        synthesis = self._synthesize_findings(findings)

        result = {
            "parent_task_id": parent_task.id,
            "findings": findings,
            "synthesis": synthesis,
            "status": "success",
        }

        return result

    def _synthesize_findings(self, findings: Dict) -> str:
        """Synthesize research findings"""
        # Simple synthesis - in a real implementation, this could use AI
        synthesis = f"Research completed successfully. Processed {len(findings)} research tasks. "
        synthesis += "Key findings include information gathering and analysis results."
        return synthesis
