"""
AI Company - Main orchestration system
"""

import time
from typing import Dict, List, Optional, Any
from datetime import datetime

from .agent import Agent
from .task_manager import TaskManager
from .utils import Task, TaskPriority, Message, setup_logging, format_progress_bar

from ..agents import (
    CEOAgent,
    ProjectManagerAgent,
    ResearchDirectorAgent,
    TechLeadAgent,
    DeveloperAgent,
    ResearcherAgent,
    AnalystAgent,
    WriterAgent,
    QATesterAgent,
    ReviewerAgent,
)


class AICompany:
    """
    Main AI Company orchestration system
    - Manages all agents
    - Handles task submission and routing
    - Monitors company-wide progress
    - Provides status reporting
    """

    def __init__(self, name: str = "AI Company"):
        self.name = name
        self.logger = setup_logging("AICompany")

        # Task management
        self.task_manager = TaskManager()

        # Agent registry
        self.agents: Dict[str, Agent] = {}
        self.agents_by_type: Dict[str, List[Agent]] = {}

        # CEO
        self.ceo: Optional[CEOAgent] = None

        # Company status
        self.is_running = False
        self.start_time = None

        self.logger.info(f"Initialized {self.name}")

    def setup_company(self):
        """Set up the company structure with all agents"""
        self.logger.info("Setting up company structure...")

        # Create CEO
        self.ceo = CEOAgent(name="CEO")
        self._register_agent(self.ceo)

        # Create managers
        pm = ProjectManagerAgent(name="ProjectManager", manager="CEO")
        rd = ResearchDirectorAgent(name="ResearchDirector", manager="CEO")
        tl = TechLeadAgent(name="TechLead", manager="CEO")

        self._register_agent(pm)
        self._register_agent(rd)
        self._register_agent(tl)

        # Create workers - Developers
        for i in range(2):
            dev = DeveloperAgent(name=f"Developer_{i+1:03d}", manager="ProjectManager")
            self._register_agent(dev)

        # Create workers - Researchers
        for i in range(2):
            researcher = ResearcherAgent(
                name=f"Researcher_{i+1:03d}", manager="ResearchDirector"
            )
            self._register_agent(researcher)

        # Create workers - Analysts
        analyst = AnalystAgent(name="Analyst_001", manager="ResearchDirector")
        self._register_agent(analyst)

        # Create workers - Writers
        writer = WriterAgent(name="Writer_001", manager="ProjectManager")
        self._register_agent(writer)

        # Create workers - QA Testers
        qa = QATesterAgent(name="QATester_001", manager="ProjectManager")
        self._register_agent(qa)

        # Create workers - Reviewers
        reviewer = ReviewerAgent(name="Reviewer_001", manager="TechLead")
        self._register_agent(reviewer)

        self.logger.info(f"Company structure created with {len(self.agents)} agents")

    def _register_agent(self, agent: Agent):
        """Register an agent with the company"""
        self.agents[agent.name] = agent
        self.task_manager.register_agent(agent.name, agent)

        if agent.agent_type not in self.agents_by_type:
            self.agents_by_type[agent.agent_type] = []
        self.agents_by_type[agent.agent_type].append(agent)

    def start(self):
        """Start the company (all agents)"""
        if self.is_running:
            self.logger.warning("Company is already running")
            return

        self.logger.info(f"Starting {self.name}...")

        # Start task manager
        self.task_manager.start_routing()

        # Start all agents
        for agent_name, agent in self.agents.items():
            agent.start()
            time.sleep(0.1)  # Stagger starts

        self.is_running = True
        self.start_time = datetime.now()

        self.logger.info(f"{self.name} is now operational with {len(self.agents)} agents")

    def stop(self):
        """Stop the company (all agents)"""
        if not self.is_running:
            return

        self.logger.info(f"Shutting down {self.name}...")

        # Stop all agents
        for agent_name, agent in self.agents.items():
            agent.stop()

        # Stop task manager
        self.task_manager.stop_routing()

        self.is_running = False

        self.logger.info(f"{self.name} shut down successfully")

    def submit_task(
        self,
        description: str,
        task_type: str = "general",
        priority: TaskPriority = TaskPriority.MEDIUM,
        metadata: Optional[Dict] = None,
    ) -> str:
        """
        Submit a task to the CEO for delegation
        """
        task = Task(
            description=description,
            task_type=task_type,
            priority=priority,
            metadata=metadata or {},
        )

        task_id = self.task_manager.submit_task(task, "CEO")

        self.logger.info(f"Submitted task to CEO: {description}")
        print(f"\n{'='*60}")
        print(f"TASK SUBMITTED: {description}")
        print(f"Task ID: {task_id}")
        print(f"Priority: {priority.name}")
        print(f"{'='*60}\n")

        return task_id

    def get_company_status(self) -> Dict[str, Any]:
        """Get overall company status"""
        agent_statuses = {}

        for agent_name, agent in self.agents.items():
            if agent.is_alive():
                agent_statuses[agent_name] = {
                    "type": agent.agent_type,
                    "status": agent.status,
                    "tasks_completed": agent.tasks_completed,
                    "tasks_failed": agent.tasks_failed,
                }

        uptime = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0

        return {
            "company_name": self.name,
            "is_running": self.is_running,
            "uptime_seconds": uptime,
            "total_agents": len(self.agents),
            "active_agents": sum(1 for a in self.agents.values() if a.is_alive()),
            "agents": agent_statuses,
        }

    def print_status(self):
        """Print formatted company status"""
        status = self.get_company_status()

        print(f"\n{'='*60}")
        print(f"  {self.name.upper()} - STATUS REPORT")
        print(f"{'='*60}")
        print(f"Running: {status['is_running']}")
        print(f"Uptime: {status['uptime_seconds']:.1f}s")
        print(f"Agents: {status['active_agents']}/{status['total_agents']} active")
        print(f"\n{'Agent Performance:':-^60}")

        for agent_name, agent_status in status['agents'].items():
            completed = agent_status['tasks_completed']
            failed = agent_status['tasks_failed']
            print(f"  {agent_name:20s} | {agent_status['type']:15s} | "
                  f"✓ {completed:2d} | ✗ {failed:2d} | {agent_status['status']}")

        print(f"{'='*60}\n")

    def wait_for_task(self, task_id: str, timeout: float = 60) -> Optional[Dict]:
        """
        Wait for a task to complete and return its result
        """
        start_time = time.time()
        last_progress = {}

        print(f"Monitoring task {task_id}...")

        while time.time() - start_time < timeout:
            # Check if CEO has completed the task
            if self.ceo and self.ceo.current_task:
                if self.ceo.current_task.id == task_id:
                    progress = self.ceo.current_task.progress
                    if progress != last_progress.get(task_id, 0):
                        print(f"  Progress: {format_progress_bar(progress)}")
                        last_progress[task_id] = progress

            # Check CEO's outbox for task result
            try:
                result_msg = self.ceo.outbox.get_nowait()
                if result_msg.task_id == task_id and result_msg.message_type == "task_result":
                    print(f"\n✓ Task {task_id} completed!")
                    return result_msg.content
            except:
                pass

            time.sleep(0.5)

        print(f"\n⚠ Task {task_id} timeout after {timeout}s")
        return None

    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()

    def __repr__(self):
        return f"AICompany(name={self.name}, agents={len(self.agents)}, running={self.is_running})"
