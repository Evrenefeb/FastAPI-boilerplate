"""Shared helpers and base template for User Module V&V pipeline scripts.

Each step script in `.github/workflows/scripts/` builds on these helpers so
command execution, path checks, and GitHub Step Summary reporting stay
consistent across all V&V stages.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Iterable, Sequence

REPO_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = REPO_ROOT / "backend"


def resolve_pytest_command(*args: str) -> list[str]:
    """Return a pytest command that works both in uv CI environments and locally."""
    if shutil.which("uv"):
        return ["uv", "run", "--no-sync", "pytest", *args]
    return [sys.executable, "-m", "pytest", *args]


def collect_test_files(paths: Iterable[Path]) -> list[Path]:
    """Expand files/directories into sorted existing `test_*.py` paths."""
    found: list[Path] = []
    for path in paths:
        if path.is_file():
            found.append(path)
        elif path.is_dir():
            found.extend(sorted(path.rglob("test_*.py")))
    return found


def run_step_command(
    title: str,
    cmd: Sequence[str],
    *,
    cwd: Path = REPO_ROOT,
    extra_env: dict[str, str] | None = None,
) -> int:
    """Execute a subprocess command with clear logging and return its exit code."""
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)

    print(f"\n{'=' * 72}")
    print(f"[V&V STEP] {title}")
    print(f"CWD: {cwd}")
    print(f"CMD: {' '.join(cmd)}")
    print(f"{'=' * 72}\n", flush=True)

    result = subprocess.run(list(cmd), cwd=str(cwd), env=env, check=False)
    status = "PASSED" if result.returncode == 0 else f"FAILED (exit={result.returncode})"
    print(f"\n[V&V RESULT] {title}: {status}\n", flush=True)
    return result.returncode


def append_step_summary(markdown: str) -> None:
    """Append markdown to GitHub Actions step summary when available."""
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return
    with Path(summary_path).open("a", encoding="utf-8") as handle:
        handle.write(markdown.rstrip() + "\n\n")
