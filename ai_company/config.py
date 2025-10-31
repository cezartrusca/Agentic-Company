"""
Configuration for AI Company
"""

import os
from typing import Dict, Any

# Agent Configuration
AGENT_CONFIG = {
    "max_workers_per_type": 5,
    "task_timeout": 300,  # seconds
    "heartbeat_interval": 2,  # seconds
    "max_retries": 3,
}

# Company Hierarchy
COMPANY_STRUCTURE = {
    "CEO": {
        "role": "Chief Executive Officer",
        "reports_to": None,
        "manages": ["ProjectManager", "ResearchDirector", "TechLead"],
        "capabilities": ["strategic_planning", "task_delegation", "decision_making"],
    },
    "ProjectManager": {
        "role": "Project Manager",
        "reports_to": "CEO",
        "manages": ["Developer", "QATester", "Writer"],
        "capabilities": ["project_planning", "task_breakdown", "coordination"],
    },
    "ResearchDirector": {
        "role": "Research Director",
        "reports_to": "CEO",
        "manages": ["Researcher", "Analyst"],
        "capabilities": ["research_planning", "data_analysis", "insights"],
    },
    "TechLead": {
        "role": "Technical Lead",
        "reports_to": "CEO",
        "manages": ["Developer", "Reviewer"],
        "capabilities": ["architecture_design", "code_review", "technical_guidance"],
    },
    "Developer": {
        "role": "Software Developer",
        "reports_to": "ProjectManager",
        "manages": [],
        "capabilities": ["coding", "debugging", "testing"],
    },
    "Researcher": {
        "role": "Research Specialist",
        "reports_to": "ResearchDirector",
        "manages": [],
        "capabilities": ["information_gathering", "literature_review", "synthesis"],
    },
    "Analyst": {
        "role": "Data Analyst",
        "reports_to": "ResearchDirector",
        "manages": [],
        "capabilities": ["data_analysis", "visualization", "reporting"],
    },
    "QATester": {
        "role": "QA Tester",
        "reports_to": "ProjectManager",
        "manages": [],
        "capabilities": ["testing", "quality_assurance", "bug_reporting"],
    },
    "Writer": {
        "role": "Technical Writer",
        "reports_to": "ProjectManager",
        "manages": [],
        "capabilities": ["documentation", "writing", "editing"],
    },
    "Reviewer": {
        "role": "Code Reviewer",
        "reports_to": "TechLead",
        "manages": [],
        "capabilities": ["code_review", "quality_check", "feedback"],
    },
}

# API Configuration (for LLM integration)
API_CONFIG = {
    "provider": os.getenv("AI_PROVIDER", "anthropic"),
    "api_key": os.getenv("ANTHROPIC_API_KEY", ""),
    "model": os.getenv("AI_MODEL", "claude-3-5-sonnet-20241022"),
    "max_tokens": 4096,
    "temperature": 0.7,
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "log_dir": "logs",
}
