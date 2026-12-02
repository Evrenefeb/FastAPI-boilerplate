"""Step 2 & Step 3 Runner: User Module Unit Tests, Integration Tests, and Coverage.

Combines:
- Step 2 (Unit Testing): "backend/tests/unit/modules/user/"
- Step 3 (Integration Testing): "backend/tests/modules/user/"

Enforces the configured coverage threshold (FRQ-3.5.5, default 80%) on
"backend/src/modules/user".
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from _template_vv_step import (
    BACKEND_DIR, # Environment variable
    append_step_summary,
    collect_test_files,
    resolve_pytest_command,
    run_step_command,
)

UNIT_TEST_DIR = BACKEND_DIR / "tests" / "unit" / "modules" / "user"
INTEGRATION_TEST_DIR = BACKEND_DIR / "tests" / "modules" / "user"


def _to_backend_rel(paths: list[Path]) -> list[str]:
    return [path.relative_to(BACKEND_DIR).as_posix() for path in paths]


def main() -> int:
    
    # Discovery and setup 
    coverage_threshold = os.environ.get("COVERAGE_THRESHOLD", "80") # Ensures the coverage up to 80% 
    target_module = os.environ.get("TARGET_MODULE", "backend/src/modules/user")
    cov_target = target_module.removeprefix("backend/")

    unit_files = collect_test_files([UNIT_TEST_DIR])
    integration_files = collect_test_files([INTEGRATION_TEST_DIR])

    print(f"Discovered {len(unit_files)} Step 2 unit test file(s) in {UNIT_TEST_DIR}")
    for test_file in unit_files:
        print(f"  - {test_file.relative_to(BACKEND_DIR).as_posix()}")

    print(f"Discovered {len(integration_files)} Step 3 integration test file(s) in {INTEGRATION_TEST_DIR}")
    for test_file in integration_files:
        print(f"  - {test_file.relative_to(BACKEND_DIR).as_posix()}")

    combined_files = unit_files + integration_files
    if not combined_files:
        print("ERROR: No unit or integration test files found for the user module.", file=sys.stderr)
        return 1


    # Argument initialization 
    pytest_args = [
        *_to_backend_rel(combined_files),
        "-v",
        f"--cov={cov_target}",
        "--cov-report=term-missing",
        f"--cov-fail-under={coverage_threshold}",
    ]


    # Pipeline execution 
    cmd = resolve_pytest_command(*pytest_args)
    exit_code = run_step_command(
        f"Steps 2 & 3 - User Module Unit & Integration Tests (Coverage >= {coverage_threshold}%)",
        cmd,
        cwd=BACKEND_DIR,
        extra_env={
            "ENVIRONMENT": os.environ.get("ENVIRONMENT", "local"),
            "SECRET_KEY": os.environ.get(
                "SECRET_KEY",
                "test-secret-key-for-testing-only-32bytes",
            ),
        },
    )


    # Status evaluation
    status_icon = "PASS" if exit_code == 0 else "FAIL"
    append_step_summary(
        "\n".join(
            [
                "### Steps 2 & 3 - User Module Tests & Coverage",
                f"- **Status:** {status_icon}",
                f"- **Unit test files (Step 2):** {len(unit_files)}",
                f"- **Integration test files (Step 3):** {len(integration_files)}",
                f"- **Coverage target:** `{cov_target}` (>= {coverage_threshold}%)",
            ]
        )
    )
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
