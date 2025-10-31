#!/usr/bin/env python3
"""
Research Example - Submit research-focused tasks
"""

import time
from ai_company.core import AICompany, TaskPriority


def main():
    """Demonstrate research capabilities"""

    print("\n" + "="*60)
    print("  RESEARCH TASK DEMO")
    print("="*60 + "\n")

    company = AICompany(name="ResearchAI")
    company.setup_company()
    company.start()

    time.sleep(2)

    # Research task
    task_id = company.submit_task(
        description="Research the impact of AI on software development productivity",
        task_type="research",
        priority=TaskPriority.HIGH,
        metadata={
            "scope": "comprehensive",
            "include_analysis": True,
        }
    )

    print("\nResearch task submitted. The research team is working on it...\n")

    # Wait for results
    result = company.wait_for_task(task_id, timeout=30)

    if result:
        print("\n" + "="*60)
        print("  RESEARCH RESULTS")
        print("="*60)
        print(f"\nStatus: {result.get('status')}")

        if 'findings' in result:
            print("\nFindings:")
            for key, value in result['findings'].items():
                print(f"  {key}: {value}")

        if 'synthesis' in result:
            print(f"\nSynthesis:\n  {result['synthesis']}")

    company.print_status()
    company.stop()


if __name__ == "__main__":
    main()
