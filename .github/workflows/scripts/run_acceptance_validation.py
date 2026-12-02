"""Step 6 Runner: Acceptance & Validation Test Suite.

Combines all Step 6 test suites documented in `backend/tests/STEP6-ACCEPTANCE.md`:
1. Phase A - API contract (no database + database):
   - `backend/tests/unit/interfaces/test_phase_a_contract.py`
   - `backend/tests/integration/test_phase_a_database_contract.py`
   (Non-blocking by default because 21 checks intentionally surface open
   OpenAPI contract defects D1-D4; set `STRICT_PHASE_A=true` to enforce.)
2. Phase B/C - Functional acceptance suite (normal and reverse order):
   - `backend/tests/integration/phase_b/test_acceptance.py`
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from _template_vv_step import (
    BACKEND_DIR,
    append_step_summary,
    resolve_pytest_command,
    run_step_command,
)

PHASE_A_FILES = [
    BACKEND_DIR / "tests" / "unit" / "interfaces" / "test_phase_a_contract.py",
    BACKEND_DIR / "tests" / "integration" / "test_phase_a_database_contract.py",
]
PHASE_B_FILE = BACKEND_DIR / "tests" / "integration" / "phase_b" / "test_acceptance.py"


def _base_acceptance_env(output_dir: Path, order: str) -> dict[str, str]:
    return {
        "PHASE_B_OUTPUT": str(output_dir),
        "ACCEPTANCE_ORDER": order,
        "SESSION_TIMEOUT_MINUTES": "1",
        "SESSION_BACKEND": "memory",
        "RATE_LIMITER_BACKEND": "memory",
        "CSRF_ENABLED": "true",
        "SESSION_SECURE_COOKIES": "false",
        "EMAIL_BACKEND": "console",
        "SECRET_KEY": "acceptance_test_only_secret_key_32_bytes_minimum",
    }


def main() -> int:
    strict_phase_a = os.environ.get("STRICT_PHASE_A", "false").lower() == "true"
    output_root = Path(
        os.environ.get("STEP6_OUTPUT_ROOT", tempfile.mkdtemp(prefix="step6_vv_"))
    )
    output_root.mkdir(parents=True, exist_ok=True)

    missing = [p for p in [*PHASE_A_FILES, PHASE_B_FILE] if not p.exists()]
    if missing:
        print("ERROR: Missing Step 6 acceptance test files:", file=sys.stderr)
        for path in missing:
            print(f"  - {path}", file=sys.stderr)
        return 1

    # 1. Phase A: API contract tests (informational unless STRICT_PHASE_A=true)
    phase_a_dir = output_root / "phase-a"
    phase_a_dir.mkdir(parents=True, exist_ok=True)
    phase_a_cmd = resolve_pytest_command(
        *[p.relative_to(BACKEND_DIR).as_posix() for p in PHASE_A_FILES],
        "-rs",
    )
    phase_a_rc = run_step_command(
        "Step 6 / Phase A - API Contract Verification (D1-D4 informational)",
        phase_a_cmd,
        cwd=BACKEND_DIR,
        extra_env={
            "PHASE_A_OUTPUT": str(phase_a_dir),
            "ENVIRONMENT": "local",
            "SECRET_KEY": "acceptance_test_only_secret_key_32_bytes_minimum",
        },
    )

    # 2. Phase B/C: Functional acceptance suite (normal order)
    phase_b_normal_dir = output_root / "acceptance-normal"
    phase_b_normal_dir.mkdir(parents=True, exist_ok=True)
    phase_b_rel = PHASE_B_FILE.relative_to(BACKEND_DIR).as_posix()
    phase_b_normal_rc = run_step_command(
        "Step 6 / Phase B-C - Functional Acceptance Suite (normal order)",
        resolve_pytest_command(phase_b_rel, "-vv", "-rs"),
        cwd=BACKEND_DIR,
        extra_env=_base_acceptance_env(phase_b_normal_dir, "normal"),
    )

    # 3. Phase B/C: Functional acceptance suite (reverse order)
    phase_b_reverse_dir = output_root / "acceptance-reverse"
    phase_b_reverse_dir.mkdir(parents=True, exist_ok=True)
    phase_b_reverse_rc = run_step_command(
        "Step 6 / Phase B-C - Functional Acceptance Suite (reverse order)",
        resolve_pytest_command(phase_b_rel, "-vv", "-rs"),
        cwd=BACKEND_DIR,
        extra_env=_base_acceptance_env(phase_b_reverse_dir, "reverse"),
    )

    phase_a_label = (
        "PASS"
        if phase_a_rc == 0
        else ("FAIL (strict)" if strict_phase_a else "KNOWN DEFECTS D1-D4 (non-blocking)")
    )
    append_step_summary(
        "\n".join(
            [
                "### Step 6 - Acceptance & Validation",
                "| Suite | Result |",
                "| --- | --- |",
                f"| Phase A (API Contract) | {phase_a_label} |",
                f"| Phase B/C (Acceptance - normal) | {'PASS' if phase_b_normal_rc == 0 else 'FAIL'} |",
                f"| Phase B/C (Acceptance - reverse) | {'PASS' if phase_b_reverse_rc == 0 else 'FAIL'} |",
            ]
        )
    )

    if phase_b_normal_rc != 0 or phase_b_reverse_rc != 0:
        return 1
    if strict_phase_a and phase_a_rc != 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
