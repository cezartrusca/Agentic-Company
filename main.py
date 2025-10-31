#!/usr/bin/env python3
"""
AI Company - Main Entry Point

Example usage of the AI Company system
"""

import time
import sys
from ai_company.core import AICompany, TaskPriority


def main():
    """Main demonstration of AI Company"""

    print("\n" + "="*70)
    print("  AI COMPANY - Multi-Agent Task Automation System")
    print("="*70)

    # Create and setup the company
    company = AICompany(name="TechCorp AI")
    company.setup_company()

    # Start the company
    company.start()

    # Give agents time to initialize
    time.sleep(2)

    # Print initial status
    company.print_status()

    # Example tasks
    print("\n" + "="*70)
    print("  SUBMITTING TASKS")
    print("="*70 + "\n")

    # Task 1: Development task
    task1_id = company.submit_task(
        description="Build a REST API for user authentication with JWT tokens",
        task_type="development",
        priority=TaskPriority.HIGH,
    )

    # Task 2: Research task
    task2_id = company.submit_task(
        description="Research best practices for microservices architecture",
        task_type="research",
        priority=TaskPriority.MEDIUM,
    )

    # Task 3: Mixed task requiring multiple departments
    task3_id = company.submit_task(
        description="Implement and document a caching system for the application",
        task_type="development",
        priority=TaskPriority.HIGH,
    )

    print("\n" + "="*70)
    print("  MONITORING TASK EXECUTION")
    print("="*70 + "\n")

    # Monitor tasks
    print(f"Monitoring Task 1: {task1_id}")
    result1 = company.wait_for_task(task1_id, timeout=30)

    if result1:
        print("\n✓ Task 1 Results:")
        print(f"  Status: {result1.get('status')}")
        print(f"  Subtasks completed: {result1.get('subtasks_completed')}")

    print(f"\nMonitoring Task 2: {task2_id}")
    result2 = company.wait_for_task(task2_id, timeout=30)

    if result2:
        print("\n✓ Task 2 Results:")
        print(f"  Status: {result2.get('status')}")

    print(f"\nMonitoring Task 3: {task3_id}")
    result3 = company.wait_for_task(task3_id, timeout=30)

    if result3:
        print("\n✓ Task 3 Results:")
        print(f"  Status: {result3.get('status')}")

    # Wait a bit for all processing to complete
    time.sleep(3)

    # Print final status
    print("\n" + "="*70)
    print("  FINAL STATUS REPORT")
    print("="*70)
    company.print_status()

    # Shutdown
    print("\n" + "="*70)
    print("  SHUTTING DOWN")
    print("="*70 + "\n")
    company.stop()

    print("✓ AI Company demonstration completed successfully!\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
