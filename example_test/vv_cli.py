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
    re.compile(r"rated at \d"),
    re.compile(r"Total issues \(by severity\):"),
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
    has_lint_cfg = (REPO_ROOT / ".flake8").exists() and (REPO_ROOT / "pylintrc").exists()

    rows = [
        ("Step 1", "Static Analysis", "READY (.flake8 + pylintrc)" if has_lint_cfg else "PENDING"),
        ("Step 2", "Unit Testing", f"READY ({unit_count} files)" if unit_count else "PENDING"),
        ("Step 3", "Integration Testing", f"READY ({integ_count} files)" if integ_count else "PENDING"),
        ("Step 4", "Security Scan", "PARTIAL (Bandit ready; SonarQube pending)"),
        ("Step 5", "CI/CD Pipeline Gate", "READY"),
        ("Step 6", "Acceptance & Validation", "READY"),
    ]
    print("\nUser Module V&V Status")
    print("-" * 64)
    for step, name, state in rows:
        print(f"  {step:<7} {name:<25} {state}")


def run_step(label: str, script_name: str, extra_env: dict[str, str] | None = None) -> int:
    print(f"\nRunning {label}...")
    rc, summary = _run_script(script_name, extra_env=extra_env)
    _print_result(label, rc, summary)
    return rc


def run_full_pipeline() -> None:
    print("\n--- Full V&V Pipeline ---")
    lint_rc = run_step("Step 1 - Static Analysis", "run_static_analysis.py")
    sec_rc = run_step("Step 4 - Security Scan (Bandit)", "run_security_scan.py")
    tests_rc = run_step("Steps 2 & 3 - Tests & Coverage", "run_tests_and_coverage.py")
    accept_rc = run_step("Step 6 - Acceptance & Validation", "run_acceptance_validation.py")

    gate_env = {
        "LINT_RESULT": "success" if lint_rc == 0 else "failure",
        "SECURITY_RESULT": "success" if sec_rc == 0 else "failure",
        "TESTS_RESULT": "success" if tests_rc == 0 else "failure",
        "ACCEPTANCE_RESULT": "success" if accept_rc == 0 else "failure",
    }
    gate_rc = run_step("Step 5 - Pipeline Gate", "evaluate_pipeline_gate.py", extra_env=gate_env)

    print("\nSummary")
    print("-" * 64)
    print(f"  Step 1   Static Analysis           {'PASS' if lint_rc == 0 else 'FAIL'}")
    print(f"  Step 4   Security Scan (Bandit)    {'PASS' if sec_rc == 0 else 'FAIL'}")
    print(f"  Step 2-3 Tests & Coverage          {'PASS' if tests_rc == 0 else 'FAIL'}")
    print(f"  Step 6   Acceptance & Validation   {'PASS' if accept_rc == 0 else 'FAIL'}")
    print(f"  Step 5   Pipeline Gate             {'PASSED' if gate_rc == 0 else 'FAILED'}")


def main() -> int:
    while True:
        print("\n=== User Module V&V CLI ===")
        print("  1) Status")
        print("  2) Step 1      - Static Analysis")
        print("  3) Step 4      - Security Scan (Bandit)")
        print("  4) Steps 2 & 3 - Tests & Coverage")
        print("  5) Step 6      - Acceptance & Validation")
        print("  6) Full V&V Pipeline + Gate")
        print("  0) Exit")

        try:
            choice = input("\nSelect [0-6]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if choice == "1":
            show_status()
        elif choice == "2":
            run_step("Step 1 - Static Analysis", "run_static_analysis.py")
        elif choice == "3":
            run_step("Step 4 - Security Scan (Bandit)", "run_security_scan.py")
        elif choice == "4":
            run_step("Steps 2 & 3 - Tests & Coverage", "run_tests_and_coverage.py")
        elif choice == "5":
            run_step("Step 6 - Acceptance & Validation", "run_acceptance_validation.py")
        elif choice == "6":
            run_full_pipeline()
        elif choice == "0":
            return 0
        else:
            print("Invalid option.")


if __name__ == "__main__":
    raise SystemExit(main())
