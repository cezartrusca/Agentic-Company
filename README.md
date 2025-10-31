# AI Company - Multi-Agent Task Automation System

A sophisticated multi-agent system that simulates a company of AI agents working together to accomplish complex tasks. Each agent runs as a subprocess with its own distinct role and can collaborate with other agents to complete larger workloads.

## Features

- **Hierarchical Structure**: CEO → Managers → Workers (like a real company)
- **Intelligent Task Delegation**: Leader agent plans and delegates tasks automatically
- **Parallel Execution**: Multiple agents of the same type can work simultaneously
- **Progress Tracking**: Real-time progress updates from all agents
- **Subprocess Architecture**: Each agent runs in its own subprocess for true parallelism
- **Inter-Agent Communication**: Agents can call on each other to complete subtasks
- **Manager-Subordinate Relationships**: Agents report to their managers upon completion

## Company Structure

```
CEO (Chief Executive Officer)
├── Project Manager
│   ├── Developers (coding, implementation)
│   ├── QA Testers (testing, validation)
│   └── Writers (documentation)
├── Research Director
│   ├── Researchers (information gathering)
│   └── Analysts (data analysis)
└── Tech Lead
    └── Reviewers (code review)
```

## Agent Types

### Leadership
- **CEO**: Top-level planning, strategic task breakdown, and delegation
- **Project Manager**: Coordinates development tasks, manages dev team
- **Research Director**: Oversees research and analysis efforts
- **Tech Lead**: Provides technical guidance and architecture decisions

### Workers
- **Developer**: Writes code, implements features
- **Researcher**: Gathers information, conducts research
- **Analyst**: Analyzes data, generates insights
- **Writer**: Creates documentation
- **QA Tester**: Tests and validates quality
- **Reviewer**: Reviews code and technical work

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd Agentic-Company

# No external dependencies required! Uses Python standard library only
# Python 3.8+ required
python --version

# Optional: Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

## Quick Start

### Simple Example

```python
from ai_company.core import AICompany, TaskPriority
import time

# Create and setup company
company = AICompany(name="MyAI")
company.setup_company()

# Start the company
company.start()
time.sleep(1)  # Let agents initialize

# Submit a task to the CEO
task_id = company.submit_task(
    description="Build a REST API for user authentication",
    task_type="development",
    priority=TaskPriority.HIGH,
)

# Wait for completion
result = company.wait_for_task(task_id, timeout=30)

# Check results
if result:
    print("Task completed!", result)

# Shutdown
company.stop()
```

### Using Context Manager

```python
from ai_company.core import AICompany, TaskPriority
import time

with AICompany(name="MyAI") as company:
    company.setup_company()
    time.sleep(1)

    task_id = company.submit_task(
        description="Research best practices for microservices",
        task_type="research",
    )

    result = company.wait_for_task(task_id, timeout=30)
    company.print_status()
```

## Usage Examples

### Run the Main Demo

```bash
python main.py
```

This demonstrates:
- Company setup with multiple agents
- Submitting various types of tasks
- Monitoring task execution
- Progress tracking
- Final status reporting

### Example Scripts

```bash
# Simple single task
python ai_company/examples/simple_example.py

# Parallel task execution
python ai_company/examples/parallel_tasks.py

# Research-focused tasks
python ai_company/examples/research_example.py
```

## How It Works

### Task Flow

1. **Submit Task**: You submit a high-level task to the CEO
2. **Strategic Planning**: CEO analyzes the task and creates a strategic plan
3. **Task Breakdown**: CEO breaks the task into subtasks
4. **Delegation**: CEO delegates subtasks to appropriate managers
5. **Execution**: Managers further delegate to workers who execute in parallel
6. **Progress Updates**: Workers report progress to managers
7. **Completion**: Results bubble up through the hierarchy back to CEO
8. **Final Result**: You receive the completed task with all results

### Agent Communication

Agents communicate via message passing:

```python
# Agent sends a message
message = Message(
    sender="Developer_001",
    receiver="ProjectManager",
    content={"task_id": "...", "status": "completed"},
    message_type="task_result"
)
agent.send_message(message)
```

### Progress Tracking

Agents report progress in real-time:

```python
# In agent's execute_task method
self.report_progress(0.3, "Designing solution")
# Later...
self.report_progress(0.7, "Writing code")
# Finally...
self.report_progress(1.0, "Task completed")
```

## Advanced Usage

### Creating Custom Agents

```python
from ai_company.core import Agent, Task

class CustomAgent(Agent):
    def __init__(self, name="Custom", manager=None):
        super().__init__(agent_type="Custom", name=name, manager=manager)

    def execute_task(self, task: Task):
        """Implement your task execution logic"""
        self.report_progress(0.5, "Working...")

        # Do your work here
        result = {"status": "completed"}

        self.report_progress(1.0, "Done!")
        return result
```

### Parallel Workers

The system automatically supports multiple agents of the same type working in parallel:

```python
# In company setup, create multiple developers
for i in range(5):
    dev = DeveloperAgent(name=f"Developer_{i+1:03d}")
    company._register_agent(dev)

# Now 5 developers can work on different tasks simultaneously
```

### Task Priorities

```python
from ai_company.core import TaskPriority

# Different priority levels
task_id = company.submit_task(
    description="Critical bug fix",
    priority=TaskPriority.CRITICAL  # CRITICAL, HIGH, MEDIUM, LOW
)
```

### Task Metadata

```python
task_id = company.submit_task(
    description="Analyze user data",
    task_type="analysis",
    metadata={
        "dataset": "users_2024.csv",
        "include_visualization": True,
        "deadline": "2024-12-31"
    }
)
```

## Architecture

### Core Components

1. **Agent** (`core/agent.py`): Base class for all agents
   - Subprocess management
   - Message handling
   - Task execution
   - Progress reporting

2. **TaskManager** (`core/task_manager.py`): Central coordination
   - Message routing between agents
   - Task queue management
   - Task status tracking

3. **AICompany** (`core/company.py`): Main orchestrator
   - Company setup and lifecycle
   - Agent management
   - Task submission interface
   - Status reporting

### Agent Types

All specialized agents inherit from the base `Agent` class:

- `CEOAgent`: Strategic planning and high-level delegation
- `ProjectManagerAgent`: Development coordination
- `ResearchDirectorAgent`: Research coordination
- `TechLeadAgent`: Technical guidance
- `DeveloperAgent`: Code implementation
- `ResearcherAgent`: Information gathering
- `AnalystAgent`: Data analysis
- `WriterAgent`: Documentation
- `QATesterAgent`: Quality assurance
- `ReviewerAgent`: Code review

## Configuration

Edit `ai_company/config.py` to customize:

```python
AGENT_CONFIG = {
    "max_workers_per_type": 5,      # Max parallel workers
    "task_timeout": 300,             # Task timeout in seconds
    "heartbeat_interval": 2,         # Health check interval
    "max_retries": 3,                # Retry attempts
}
```

## Logging

Logs are automatically created in the `logs/` directory:

- `AICompany.log`: Main company orchestration
- `CEO.log`: CEO agent activity
- `ProjectManager.log`: Project manager activity
- `Developer_001.log`: Individual developer logs
- etc.

## Status Monitoring

Check company status at any time:

```python
# Get status dictionary
status = company.get_company_status()

# Print formatted status
company.print_status()
```

Output:
```
============================================================
  AI COMPANY - STATUS REPORT
============================================================
Running: True
Uptime: 45.3s
Agents: 12/12 active

Agent Performance:
  CEO                  | CEO             | ✓  3 | ✗  0 | working
  ProjectManager       | ProjectManager  | ✓  5 | ✗  0 | idle
  Developer_001        | Developer       | ✓  2 | ✗  0 | working
  ...
============================================================
```

## Troubleshooting

### Agents not starting

Make sure to call `start()` after `setup_company()`:

```python
company.setup_company()
company.start()  # Don't forget this!
```

### Tasks timing out

Increase the timeout or check agent logs:

```python
result = company.wait_for_task(task_id, timeout=60)  # Increase timeout
```

### Import errors

Ensure you're running from the correct directory:

```bash
# From Agentic-Company directory
python main.py

# Or
python -m ai_company.examples.simple_example
```

## Future Enhancements

Potential additions:
- Integration with actual LLM APIs (Claude, GPT, etc.)
- Persistent task queue with database
- Web UI for monitoring
- REST API for task submission
- Agent skill specialization
- Learning from past tasks
- Resource management and load balancing
- Fault tolerance and auto-recovery

## Contributing

This is a demonstration project showing multi-agent architecture. Feel free to:
- Add new agent types
- Improve task delegation logic
- Add real AI/LLM integration
- Enhance progress tracking
- Add visualization tools

## License

MIT License - feel free to use and modify as needed.

---

**Built with Python's multiprocessing for true parallel agent execution!**
