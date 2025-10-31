#!/usr/bin/env python3
"""
Simple Example - Quick start with AI Company
"""

import time
from ai_company.core import AICompany, TaskPriority


def main():
    """Simple demonstration"""

    # Create company
    company = AICompany(name="SimpleAI")
    company.setup_company()

    # Start company (or use context manager)
    with company:
        # Wait for startup
        time.sleep(1)

        # Submit a task
        task_id = company.submit_task(
            description="Create a Python function to calculate Fibonacci numbers",
            task_type="development",
            priority=TaskPriority.HIGH,
        )

        # Wait for completion
        result = company.wait_for_task(task_id, timeout=20)

        if result:
            print("\n✓ Task completed successfully!")
            print(f"Results: {result}")
        else:
            print("\n✗ Task failed or timed out")

        # Show status
        company.print_status()


if __name__ == "__main__":
    main()
