"""Step 1 Runner: Static Code Analysis (Flake8 & Pylint).

Analyzes `backend/src/modules/user` using the Step 1 team configurations:
- `.flake8` (PEP 8 style & cyclomatic complexity)
- `pylintrc` (code quality & error detection; fails CI only on E/F errors per FRQ-3.1.4)
"""

from __future__ import annotations

import os
import sys

from _template_vv_step import (
    REPO_ROOT,
    append_step_summary,
    run_step_command,
)


def main() -> int:
    target_module = os.environ.get("TARGET_MODULE", "backend/src/modules/user")
    target_path = REPO_ROOT / target_module
    if not target_path.exists():
        print(f"ERROR: Target module path not found: {target_path}", file=sys.stderr)
        return 1

    flake8_rc = run_step_command(
        "Step 1 - Flake8 Static Analysis (PEP 8 & Complexity)",
        [sys.executable, "-m", "flake8", "--config=.flake8", target_module],
        cwd=REPO_ROOT,
    )

    pylint_rc = run_step_command(
        "Step 1 - Pylint Static Analysis (Code Quality & Critical Errors)",
        [
            sys.executable,
            "-m",
            "pylint",
            "--rcfile=pylintrc",
            "--fail-on=E,F",
            "--fail-under=0",
            target_module,
        ],
        cwd=REPO_ROOT,
    )

    overall_rc = 0 if (flake8_rc == 0 and pylint_rc == 0) else 1
    append_step_summary(
        "\n".join(
            [
                "### Step 1 - Static Code Analysis",
                "| Tool | Config | Result |",
                "| --- | --- | --- |",
                f"| Flake8 | `.flake8` | {'PASS' if flake8_rc == 0 else 'FAIL'} |",
                f"| Pylint (`--fail-on=E,F`) | `pylintrc` | {'PASS' if pylint_rc == 0 else 'FAIL'} |",
                f"\n- **Target:** `{target_module}`",
            ]
        )
    )
    return overall_rc


if __name__ == "__main__":
    raise SystemExit(main())
