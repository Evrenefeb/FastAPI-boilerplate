"""Minimal CLI demo for the User Module V&V Pipeline (SEN4931 Group 5).

Invokes the existing CI runner scripts under `.github/workflows/scripts/`
and displays concise, noise-free results for live demonstration.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / ".github" / "workflows" / "scripts"
USER_TESTS_DIR = REPO_ROOT / "backend" / "tests" / "modules" / "user"
UNIT_TESTS_DIR = REPO_ROOT / "backend" / "tests" / "unit" / "modules" / "user"

SUMMARY_PATTERNS = (
    re.compile(r"\[V&V RESULT\]"),
    re.compile(r"\[GATE (PASSED|FAILED)\]"),
    re.compile(r"^\*\s+Step"),
    re.compile(r"^\s*TOTAL\s+\d+"),
    re.compile(r"\b\d+\s+passed\b"),
    re.compile(r"\b\d+\s+failed\b"),
    re.compile(r"FAIL Required test coverage"),
    re.compile(r"(ModuleNotFoundError|ImportError|ERROR):"),
)


def _extract_summary(output: str, failed: bool) -> list[str]:
    """Keep only high-signal result lines; drop verbose debug output."""
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    seen: set[str] = set()
    matched: list[str] = []
    for line in lines:
        if any(p.search(line) for p in SUMMARY_PATTERNS) and line not in seen:
            seen.add(line)
            matched.append(line)
    if matched:
        return matched
    if failed:
        return lines[-6:] if lines else ["Command failed with no output."]
    return lines[-2:] if lines else ["Completed."]


def _run_script(script_name: str, extra_env: dict[str, str] | None = None) -> tuple[int, list[str]]:
    """Run an existing V&V runner script with minimal terminal output."""
    script_path = SCRIPTS_DIR / script_name
    if not script_path.exists():
        return 1, [f"Missing script: {script_path.relative_to(REPO_ROOT)}"]

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    if extra_env:
        env.update(extra_env)

    proc = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    combined = "\n".join(part for part in (proc.stdout, proc.stderr) if part)
    return proc.returncode, _extract_summary(combined, failed=proc.returncode != 0)


def _print_result(label: str, rc: int, summary: list[str]) -> None:
    status = "PASS" if rc == 0 else "FAIL"
    print(f"\n[{status}] {label}")
    for line in summary:
        print(f"  {line}")


def show_status() -> None:
    unit_count = len(list(UNIT_TESTS_DIR.glob("test_*.py"))) if UNIT_TESTS_DIR.exists() else 0
    integ_count = len(list(USER_TESTS_DIR.glob("test_*.py"))) if USER_TESTS_DIR.exists() else 0

    rows = [
        ("Step 1", "Static Analysis", "PENDING (placeholder)"),
        ("Step 2", "Unit Testing", f"READY ({unit_count} files)" if unit_count else "PENDING"),
        ("Step 3", "Integration Testing", f"READY ({integ_count} files)" if integ_count else "PENDING"),
        ("Step 4", "Security Scan", "PENDING (placeholder)"),
        ("Step 5", "CI/CD Pipeline Gate", "READY"),
        ("Step 6", "Acceptance & Validation", "READY"),
    ]
    print("\nUser Module V&V Status")
    print("-" * 56)
    for step, name, state in rows:
        print(f"  {step:<7} {name:<25} {state}")


def run_tests_step() -> int:
    print("\nRunning Steps 2 & 3 (Tests & Coverage)...")
    rc, summary = _run_script("run_tests_and_coverage.py")
    _print_result("Steps 2 & 3 - Tests & Coverage", rc, summary)
    return rc


def run_acceptance_step() -> int:
    print("\nRunning Step 6 (Acceptance & Validation)...")
    rc, summary = _run_script("run_acceptance_validation.py")
    _print_result("Step 6 - Acceptance & Validation", rc, summary)
    return rc


def run_full_pipeline() -> None:
    print("\n--- Full V&V Pipeline ---")
    print("[PENDING] Step 1 - Static Analysis (placeholder -> success)")
    print("[PENDING] Step 4 - Security Scan   (placeholder -> success)")

    tests_rc = run_tests_step()
    accept_rc = run_acceptance_step()

    gate_env = {
        "LINT_RESULT": "success",
        "SECURITY_RESULT": "success",
        "TESTS_RESULT": "success" if tests_rc == 0 else "failure",
        "ACCEPTANCE_RESULT": "success" if accept_rc == 0 else "failure",
    }
    print("\nEvaluating Step 5 (Pipeline Gate)...")
    gate_rc, gate_summary = _run_script("evaluate_pipeline_gate.py", extra_env=gate_env)
    _print_result("Step 5 - Pipeline Gate", gate_rc, gate_summary)

    print("\nSummary")
    print("-" * 56)
    print("  Step 1  Static Analysis           PENDING (placeholder)")
    print("  Step 4  Security Scan             PENDING (placeholder)")
    print(f"  Step 2-3 Tests & Coverage         {'PASS' if tests_rc == 0 else 'FAIL'}")
    print(f"  Step 6  Acceptance & Validation   {'PASS' if accept_rc == 0 else 'FAIL'}")
    print(f"  Step 5  Pipeline Gate             {'PASSED' if gate_rc == 0 else 'FAILED'}")


def main() -> int:
    while True:
        print("\n=== User Module V&V CLI ===")
        print("  1) Status")
        print("  2) Steps 2 & 3 - Tests & Coverage")
        print("  3) Step 6      - Acceptance & Validation")
        print("  4) Full V&V Pipeline + Gate")
        print("  0) Exit")

        try:
            choice = input("\nSelect [0-4]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if choice == "1":
            show_status()
        elif choice == "2":
            run_tests_step()
        elif choice == "3":
            run_acceptance_step()
        elif choice == "4":
            run_full_pipeline()
        elif choice == "0":
            return 0
        else:
            print("Invalid option.")


if __name__ == "__main__":
    raise SystemExit(main())
