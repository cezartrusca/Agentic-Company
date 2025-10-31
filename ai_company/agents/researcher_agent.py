"""
Researcher Agent - Gathers and analyzes information
"""

import time
from typing import Any
from ..core import Agent, Task


class ResearcherAgent(Agent):
    """
    Researcher: Gathers information and conducts research
    - Information gathering
    - Literature review
    - Data collection
    - Reports to Research Director
    """

    def __init__(self, name: str = "Researcher_001", manager: str = "ResearchDirector"):
        super().__init__(agent_type="Researcher", name=name, manager=manager)
        self.research_completed = 0

    def execute_task(self, task: Task) -> Any:
        """Execute research task"""
        self.logger.info(f"Researcher investigating: {task.description}")

        # Simulate research phases
        phases = [
            ("Defining research scope", 0.2),
            ("Gathering sources", 0.4),
            ("Reviewing literature", 0.6),
            ("Collecting data", 0.8),
            ("Compiling findings", 1.0),
        ]

        findings = {
            "sources": [],
            "data_points": [],
            "key_insights": [],
        }

        for phase_name, progress in phases:
            self.report_progress(progress, phase_name)
            time.sleep(0.4)

            if "sources" in phase_name.lower():
                findings["sources"].extend([
                    f"Source 1 for {task.description}",
                    f"Source 2 for {task.description}",
                ])

            elif "data" in phase_name.lower():
                findings["data_points"].extend([
                    f"Data point 1 related to {task.description}",
                    f"Data point 2 related to {task.description}",
                ])

            elif "compiling" in phase_name.lower():
                findings["key_insights"].append(
                    f"Key insight: Research shows {task.description} is well-documented"
                )

        self.research_completed += 1

        return {
            "task_id": task.id,
            "findings": findings,
            "status": "completed",
            "message": f"Research completed for: {task.description}",
        }

    def on_start(self):
        """Called when researcher starts"""
        self.logger.info(f"{self.name} ready to research!")
