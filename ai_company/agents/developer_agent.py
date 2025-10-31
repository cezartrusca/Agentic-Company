"""
Developer Agent - Writes code and implements features
"""

import time
from typing import Any
from ..core import Agent, Task


class DeveloperAgent(Agent):
    """
    Developer: Implements code solutions
    - Writes code
    - Debugs issues
    - Implements features
    - Reports to Project Manager
    """

    def __init__(self, name: str = "Developer_001", manager: str = "ProjectManager"):
        super().__init__(agent_type="Developer", name=name, manager=manager)
        self.code_written = 0

    def execute_task(self, task: Task) -> Any:
        """Execute development task"""
        self.logger.info(f"Developer working on: {task.description}")

        # Simulate development phases
        phases = [
            ("Understanding requirements", 0.2),
            ("Designing solution", 0.4),
            ("Writing code", 0.7),
            ("Testing locally", 0.9),
            ("Finalizing", 1.0),
        ]

        result = {"code": [], "files_modified": [], "tests_written": []}

        for phase_name, progress in phases:
            self.report_progress(progress, phase_name)
            time.sleep(0.5)  # Simulate work time

            # Generate phase-specific output
            if "code" in phase_name.lower():
                result["code"].append(f"# Code for: {task.description}")
                result["files_modified"].append(f"module_{task.id}.py")

            elif "test" in phase_name.lower():
                result["tests_written"].append(f"test_{task.id}.py")

        self.code_written += 1

        self.logger.info(f"Development completed: {task.description}")

        return {
            "task_id": task.id,
            "implementation": result,
            "status": "completed",
            "message": f"Successfully implemented: {task.description}",
        }

    def on_start(self):
        """Called when developer starts"""
        self.logger.info(f"{self.name} ready to code!")

    def on_stop(self):
        """Called when developer stops"""
        self.logger.info(f"{self.name} completed {self.code_written} implementations")
