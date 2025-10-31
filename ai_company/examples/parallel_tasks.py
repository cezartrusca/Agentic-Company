#!/usr/bin/env python3
"""
Parallel Tasks Example - Submit multiple tasks that execute in parallel
"""

import time
from ai_company.core import AICompany, TaskPriority


def main():
    """Demonstrate parallel task execution"""

    print("\n" + "="*60)
    print("  PARALLEL TASK EXECUTION DEMO")
    print("="*60 + "\n")

    company = AICompany(name="ParallelAI")
    company.setup_company()
    company.start()

    time.sleep(2)

    # Submit multiple tasks in parallel
    tasks = []

    print("Submitting 5 tasks in parallel...\n")

    for i in range(5):
        task_id = company.submit_task(
            description=f"Task {i+1}: Process dataset_{i+1}.csv and generate report",
            task_type="development" if i % 2 == 0 else "research",
            priority=TaskPriority.MEDIUM,
        )
        tasks.append(task_id)

    print(f"\n✓ Submitted {len(tasks)} tasks\n")
    print("Tasks are now being processed by multiple agents in parallel...\n")

    # Monitor all tasks
    results = []
    for task_id in tasks:
        print(f"Waiting for {task_id}...")
        result = company.wait_for_task(task_id, timeout=25)
        if result:
            results.append(result)
            print(f"  ✓ Completed\n")

    # Final report
    print("\n" + "="*60)
    print(f"  RESULTS: {len(results)}/{len(tasks)} tasks completed")
    print("="*60)

    company.print_status()
    company.stop()


if __name__ == "__main__":
    main()
