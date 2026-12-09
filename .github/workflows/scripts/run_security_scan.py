"""Step 4 / FRQ-3.5.3 Runner: Security Scan (Bandit SAST).

Scans `backend/src/modules/user` with Bandit for security vulnerabilities,
weak cryptography, and credential leaks. Enforces zero Medium/High severity
findings (`-ll`). SonarQube integration remains pending Step 4 team config.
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

    bandit_rc = run_step_command(
        "Step 4 - Bandit Security Scan (Medium/High Severity Gate)",
        [sys.executable, "-m", "bandit", "-r", target_module, "-ll"],
        cwd=REPO_ROOT,
    )

    append_step_summary(
        "\n".join(
            [
                "### Step 4 - Security Scan (SAST)",
                "| Tool | Scope | Result |",
                "| --- | --- | --- |",
                f"| Bandit (`-ll`) | `{target_module}` | {'PASS' if bandit_rc == 0 else 'FAIL'} |",
                "| SonarQube | Pending Step 4 teammate config | `PENDING` |",
            ]
        )
    )
    return bandit_rc


if __name__ == "__main__":
    raise SystemExit(main())
