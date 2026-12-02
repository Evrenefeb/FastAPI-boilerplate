"""Step 5 Runner: V&V Pipeline Gate Evaluator.

Evaluates upstream job statuses from GitHub Actions (`needs.<job>.result`)
and fails the pipeline if any required verification stage did not succeed.
"""

from __future__ import annotations

import os
import sys

from _template_vv_step import append_step_summary


def main() -> int:
    stages = [
        ("Step 1 - Static Analysis", os.environ.get("LINT_RESULT", "unknown"), True),
        ("Step 4 - Security Scan", os.environ.get("SECURITY_RESULT", "unknown"), True),
        ("Steps 2 & 3 - Tests & Coverage", os.environ.get("TESTS_RESULT", "unknown"), True),
        ("Step 6 - Acceptance & Validation", os.environ.get("ACCEPTANCE_RESULT", "unknown"), True),
    ]

    print("\n" + "=" * 72)
    print("Step 5 - V&V Pipeline Gate Summary")


    failed_stages: list[str] = []
    summary_lines = [
        "### Step 5 - V&V Pipeline Gate",
        "| Stage | Result | Required |",
        "| --- | --- | --- |",
    ]

    for name, result, required in stages:
        print(f"  - {name:<36} : {result} (required={required})")
        summary_lines.append(f"| {name} | `{result}` | {'Yes' if required else 'No'} |")
        if required and result != "success":
            failed_stages.append(f"{name} ({result})")
            
            

    if failed_stages:
        summary_lines.append("")
        summary_lines.append(f"**Gate Status:** FAILED — blocked by: {', '.join(failed_stages)}")
        append_step_summary("\n".join(summary_lines))
        print("\n[GATE FAILED] Unsuccessful required stages:", file=sys.stderr)
        for item in failed_stages:
            print(f"  * {item}", file=sys.stderr)
        return 1

    summary_lines.append("")
    summary_lines.append("**Gate Status:** PASSED — all required V&V stages succeeded.")
    append_step_summary("\n".join(summary_lines))
    print("\n[GATE PASSED] All required V&V stages succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
