# SEN4931 — Step 5 Final Report: CI/CD Automation

**Course:** SEN4931 — Special Topics in Software Engineering I  
**Group:** Group 5  
**Target Open-Source Project:** `benavlabs/FastAPI-boilerplate` (Target Module: `backend/src/modules/user/`)  
**Role & Owner:** Step 5 — CI/CD Automation (Evren Efe Balcı — 2366632)  

---

## 1. Introduction

### 1.1 Purpose of Step 5
Step 5 (**CI/CD Automation**) serves as the central orchestration layer of Group 5's Verification & Validation (V&V) lifecycle for the `user` module (`backend/src/modules/user/`). While Steps 1, 2, 3, 4, and 6 produce individual verification artifacts (static analysis rules, unit tests, integration tests, security checks, and acceptance/contract suites), Step 5 automates their execution on every relevant repository change and enforces a unified quality gate before code is integrated into protected branches.

### 1.2 Objectives & Functional Requirements
The design and implementation of Step 5 directly address Functional Requirements **FRQ-3.5.1 – FRQ-3.5.7** and Section **4.5** of the project report:

- **Targeted Triggering (FRQ-3.5.1):** Automatically trigger on `push` and `pull_request` events targeting `main`/`dev` (plus `feature/ci` during integration) using GitHub Actions `paths` filtering scoped to `backend/src/modules/user/`, its test suites, lint configs, and dependency manifests.
- **Environment & Dependency Caching (FRQ-3.5.2):** Provision Python 3.11 and cache dependencies (`pip` cache via `actions/setup-python@v5` and `uv.lock` cache via `astral-sh/setup-uv@v5`) to minimize build times.
- **Automated Security Scanning (FRQ-3.5.3):** Execute Bandit SAST scans across `backend/src/modules/user/` to detect security vulnerabilities, weak cryptography, and credential leaks.
- **Build Status Visibility (FRQ-3.5.4):** Surface pass/fail outcomes automatically via GitHub commit status checks and structured Markdown tables in `$GITHUB_STEP_SUMMARY`.
- **Automated Testing & Coverage Gate (FRQ-3.5.5):** Execute unit and integration test suites with `pytest-cov` and enforce a minimum **80%** coverage threshold on `backend/src/modules/user/`.
- **Code Style Enforcement (FRQ-3.5.6):** Run Flake8 and Pylint against the user module using team-defined style and quality rules.
- **Scope Boundary (FRQ-3.5.7):** Continuous Deployment (CD) to a live production server is explicitly excluded from this academic V&V scope.

### 1.3 End Goals
1. A parallel, isolated, and reproducible GitHub Actions V&V pipeline where all verification stages run concurrently and feed into a single deterministic **Pipeline Gate**.
2. Modular, maintainable Python runner scripts decoupled from YAML syntax so every stage can be executed identically both in GitHub Actions and locally.
3. Clear, auditable execution evidence (step summaries, JUnit XML reports, and uploaded artifacts) for every run.

---

## 2. Weekly Progress & Execution

### Week 1 — Workflow Design & Analysis
- Analyzed the `FastAPI-boilerplate` workspace architecture (`uv` workspace, `backend/` package layout, and `backend/src/modules/user/` boundaries).
- Drafted the initial CI prototype (`.github/mainci.yml`), defined the parallel job topology (Static Analysis, Security Scan, Tests & Coverage, Acceptance & Validation, and Pipeline Gate), and established path-filtering and caching strategies to avoid wasting CI runner minutes on unrelated changes.

### Week 2 — GitHub Actions Development
- Replaced the initial draft with the structured `.github/workflows/user_vv_pipeline.yml` workflow and documented the target folder layout in `.github/intended_folder_structure.txt`.
- Configured `push`, `pull_request`, and `workflow_dispatch` triggers, SHA-pinned `actions/checkout`, Python 3.11 setup, `uv` workspace synchronization with lockfile caching, and read-only least-privilege permissions (`contents: read`).

### Week 3 — Test Automation & Runner Script Integration
- Refactored inline shell commands into a clean modular Python runner architecture under `.github/workflows/scripts/`:
  - `_template_vv_step.py`: Shared helper for `uv`/local `pytest` resolution, file discovery, standardized step logging, and `$GITHUB_STEP_SUMMARY` reporting.
  - `run_tests_and_coverage.py`: Discovers and runs Step 2 unit tests and Step 3 integration tests with `--cov=src/modules/user --cov-fail-under=80`.
  - `run_acceptance_validation.py`: Integrates Step 6 Phase A (API contract verification, handling known defects D1–D4 non-blockingly unless `STRICT_PHASE_A=true`) and Phase B/C (normal and reverse execution order), with artifact upload.
  - `evaluate_pipeline_gate.py`: Aggregates upstream job outcomes (`needs.<job>.result`) and enforces the final pass/fail Pipeline Gate.
- Merged `feature/integration-testing` (Step 3) and `feature/acceptance-validation` (Step 6) into `feature/ci` and verified end-to-end orchestration.

### Week 4 — Refinements, Integration & Final Verification
In Week 4, the focus shifted to closing remaining integration gaps, performing end-to-end validation checks, and polishing the deliverables:

- **Step 1 Static Analysis Integration:** Following the merge of `feature/static-analysis` (`.flake8` and `pylintrc`), implemented `.github/workflows/scripts/run_static_analysis.py` and replaced the Step 1 placeholder in both workflows with live Flake8 + Pylint (`--fail-on=E,F`) execution. Added `.flake8` and `pylintrc` to workflow `paths` triggers.
- **Step 4 / FRQ-3.5.3 Bandit Activation:** Implemented `.github/workflows/scripts/run_security_scan.py` running `bandit -r backend/src/modules/user -ll` to directly satisfy FRQ-3.5.3 while clearly marking SonarQube as pending Step 4 team configuration.
- **Step-by-Step Validation Workflow:** Added `.github/workflows/user_vv_step_validation.yml` to run and report Steps 1–6 individually on `feature/ci` with JUnit XML outputs, per-step evidence artifact uploads, and a consolidated validation summary table.
- **Local Verification CLI:** Built a zero-dependency interactive CLI (`example_test/vv_cli.py`) that invokes the exact CI runner scripts locally with concise, noise-free output for live demonstration.
- **Final Verification Checks:**
  - Validated YAML syntax of both `.github/workflows/user_vv_pipeline.yml` and `.github/workflows/user_vv_step_validation.yml` via `yaml.safe_load`.
  - Compiled and syntax-checked all 7 Python scripts (`_template_vv_step.py`, `run_static_analysis.py`, `run_security_scan.py`, `run_tests_and_coverage.py`, `run_acceptance_validation.py`, `evaluate_pipeline_gate.py`, and `example_test/vv_cli.py`) with `python -m py_compile` (zero errors).
  - Cleaned up workflow formatting, synchronized `.github/intended_folder_structure.txt`, and verified branch consistency on `feature/ci`.

---

## 3. Conclusion

### 3.1 Deliverables
| Deliverable | Path | Purpose |
| --- | --- | --- |
| Main V&V CI Workflow | `.github/workflows/user_vv_pipeline.yml` | Parallel V&V pipeline with path filters, caching, and final Pipeline Gate |
| Step-by-Step Validation Workflow | `.github/workflows/user_vv_step_validation.yml` | Isolated per-step validation with JUnit XML & artifact evidence |
| Shared Runner Template | `.github/workflows/scripts/_template_vv_step.py` | Reusable subprocess execution, pytest resolution, and summary helpers |
| Step 1 Runner | `.github/workflows/scripts/run_static_analysis.py` | Runs Flake8 (`.flake8`) and Pylint (`pylintrc`) on `user` module |
| Step 4 Runner | `.github/workflows/scripts/run_security_scan.py` | Runs Bandit SAST scan (`-ll`) per FRQ-3.5.3 |
| Steps 2 & 3 Runner | `.github/workflows/scripts/run_tests_and_coverage.py` | Runs Unit + Integration tests and enforces `>= 80%` coverage |
| Step 6 Runner | `.github/workflows/scripts/run_acceptance_validation.py` | Runs Phase A contract checks and Phase B/C normal & reverse suites |
| Step 5 Gate Evaluator | `.github/workflows/scripts/evaluate_pipeline_gate.py` | Enforces unified pass/fail gate across all required V&V jobs |
| Local Demo CLI | `example_test/vv_cli.py` | Minimal interactive terminal interface for live pipeline demonstration |
| Structure Reference | `.github/intended_folder_structure.txt` | Concise map of the CI workflow and script layout |

### 3.2 Completion Status
**Step 5 (CI/CD Automation) is successfully completed.** All mandatory (`must`) and recommended (`should`) requirements (**FRQ-3.5.1, FRQ-3.5.2, FRQ-3.5.3, FRQ-3.5.5, FRQ-3.5.6, FRQ-3.5.7**) are fully implemented, syntax-verified, and integrated on the `feature/ci` branch. Every currently available verification suite in the repository is automatically discovered, executed, and gated.

### 3.3 Remaining Gaps & Cross-Step Dependencies (Eksikler)
- **Step 4 — SonarQube Integration (External Dependency):** While Bandit SAST scanning is active and satisfies FRQ-3.5.3, no `feature/security-testing` branch, `sonar-project.properties`, or SonarQube/SonarCloud token setup has been submitted by Step 4 yet.
- **Step 2 — Custom Unit Tests (External Dependency):** The `origin/feature/unit-testing` branch currently has no new commits beyond `upstream/main`; the pipeline therefore executes the 7 baseline upstream unit test files in `backend/tests/unit/modules/user/` alongside Step 3's 5 integration tests. Once Step 2 pushes new unit tests into `backend/tests/unit/modules/user/`, `run_tests_and_coverage.py` will pick them up automatically with zero CI changes.
- **External Chat Notifications (Optional FRQ-3.5.4):** Rather than adding external Slack/Discord webhook secrets, build status reporting is handled natively through GitHub commit status checks and `$GITHUB_STEP_SUMMARY` tables.

### 3.4 Extra Contributions (Ekstralar)
- **Modular Python Runner Architecture (`_template_vv_step.py`):** Decoupled execution logic from GitHub Actions YAML, making every CI stage portable and testable outside GitHub.
- **Dual-Workflow Strategy:** Added `user_vv_step_validation.yml` alongside `user_vv_pipeline.yml` to produce granular per-step JUnit XML files and downloadable test evidence artifacts.
- **Supply-Chain & Permission Hardening:** Enforced `permissions: contents: read` and pinned `actions/checkout` to an immutable commit SHA.
- **Interactive Local V&V CLI (`example_test/vv_cli.py`):** Provided a clean, minimal terminal menu for live professor demonstrations without verbose pytest/debug log clutter.
- **Rich Markdown Dashboards:** Automated `$GITHUB_STEP_SUMMARY` reporting across every stage and the final Pipeline Gate for immediate visual inspection in GitHub Actions.
