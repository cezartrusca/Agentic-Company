"""
Writer Agent - Creates documentation and written content
"""

import time
from typing import Any
from ..core import Agent, Task


class WriterAgent(Agent):
    """
    Writer: Creates documentation and written materials
    - Technical documentation
    - User guides
    - Reports
    - Reports to Project Manager
    """

    def __init__(self, name: str = "Writer_001", manager: str = "ProjectManager"):
        super().__init__(agent_type="Writer", name=name, manager=manager)
        self.documents_written = 0

    def execute_task(self, task: Task) -> Any:
        """Execute writing task"""
        self.logger.info(f"Writer creating: {task.description}")

        phases = [
            ("Outlining content", 0.2),
            ("Writing draft", 0.5),
            ("Reviewing and editing", 0.8),
            ("Finalizing document", 1.0),
        ]

        document = {
            "title": task.description,
            "sections": [],
            "word_count": 0,
        }

        for phase_name, progress in phases:
            self.report_progress(progress, phase_name)
            time.sleep(0.3)

            if "outlining" in phase_name.lower():
                document["sections"] = [
                    "Introduction",
                    "Main Content",
                    "Conclusion",
                ]

            elif "writing" in phase_name.lower():
                document["word_count"] = 500

        self.documents_written += 1

        return {
            "task_id": task.id,
            "document": document,
            "status": "completed",
            "message": f"Documentation created for: {task.description}",
        }
