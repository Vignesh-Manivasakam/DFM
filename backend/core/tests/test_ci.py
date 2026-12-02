"""
Tests for Milestone 6: US-004 (Lint, format, typecheck, Makefile, and CI workflow).

Automated verification of:
- TC-004-01: Backend ruff check & ruff format --check exit 0 on clean tree.
- TC-004-02: Frontend npm run lint & npm run typecheck exit 0.
- TC-004-03: Unused import reports F401.
- TC-004-04: TypeScript type error reports TS2322 (via ephemeral probe file).
- CI Workflow Structure: .github/workflows/ci.yml triggers, services, steps, ordering, and env vars.
- Root Makefile Structure: targets test, lint, format, check matching CLAUDE.md §5.
"""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

# Robust repository path resolution
_HERE = Path(__file__).resolve()
if "core" in _HERE.parts and "tests" in _HERE.parts:
    BACKEND_DIR = _HERE.parents[2]
    REPO_ROOT = BACKEND_DIR.parent
else:
    # Running outside backend/core/tests/ (e.g. from agent workspace)
    BACKEND_DIR = Path("F:/AI/DFM/DFM/backend").resolve()
    REPO_ROOT = BACKEND_DIR.parent

FRONTEND_DIR = REPO_ROOT / "frontend"
CI_WORKFLOW_FILE = REPO_ROOT / ".github" / "workflows" / "ci.yml"
MAKEFILE_FILE = REPO_ROOT / "Makefile"


def _resolve_binary(binary_name: str) -> str:
    """Resolve executable binary path cross-platform (handling Windows .CMD/.EXE)."""
    resolved = shutil.which(binary_name)
    return resolved if resolved else binary_name


def _require_frontend_deps() -> str:
    """
    Ensure npm executable and frontend/node_modules exist.
    If node_modules is missing, skips the test gracefully to allow isolated backend runs.
    """
    npm_bin = _resolve_binary("npm")
    if not shutil.which("npm"):
        pytest.skip("npm executable not found in PATH")

    node_modules_dir = FRONTEND_DIR / "node_modules"
    if not node_modules_dir.is_dir():
        pytest.skip("frontend/node_modules not found; run npm ci first")

    return npm_bin


# ==============================================================================
# TC-004-01: Backend Lint & Format (Clean Repository Tree)
# ==============================================================================
def test_tc_004_01_backend_clean_tree():
    """
    TC-004-01: Run backend lint commands on clean tree; verify exit 0.
    Executes:
      1. cd backend && uv run ruff check .
      2. cd backend && uv run ruff format --check .
    """
    uv_bin = _resolve_binary("uv")

    # 1. ruff check .
    res_check = subprocess.run(
        [uv_bin, "run", "ruff", "check", "."],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
    )
    assert res_check.returncode == 0, (
        f"ruff check failed with exit code {res_check.returncode}:\n"
        f"STDOUT:\n{res_check.stdout}\nSTDERR:\n{res_check.stderr}"
    )

    # 2. ruff format --check .
    res_format = subprocess.run(
        [uv_bin, "run", "ruff", "format", "--check", "."],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
    )
    assert res_format.returncode == 0, (
        f"ruff format --check failed with exit code {res_format.returncode}:\n"
        f"STDOUT:\n{res_format.stdout}\nSTDERR:\n{res_format.stderr}"
    )


# ==============================================================================
# TC-004-02: Frontend Lint & Typecheck (Clean Repository Tree)
# ==============================================================================
def test_tc_004_02_frontend_clean_tree():
    """
    TC-004-02: Run frontend lint + typecheck on clean tree; verify exit 0.
    Executes:
      1. cd frontend && npm run typecheck
      2. cd frontend && npm run lint (if script is present in package.json)
    """
    npm_bin = _require_frontend_deps()

    # 1. Typecheck: npm run typecheck
    res_typecheck = subprocess.run(
        [npm_bin, "run", "typecheck"],
        cwd=FRONTEND_DIR,
        capture_output=True,
        text=True,
        shell=(sys.platform == "win32"),
    )
    assert res_typecheck.returncode == 0, (
        f"npm run typecheck failed with exit code {res_typecheck.returncode}:\n"
        f"STDOUT:\n{res_typecheck.stdout}\nSTDERR:\n{res_typecheck.stderr}"
    )

    # 2. Lint: npm run lint
    pkg_json_file = FRONTEND_DIR / "package.json"
    assert pkg_json_file.is_file(), f"frontend/package.json not found at {pkg_json_file}"
    pkg_data = json.loads(pkg_json_file.read_text(encoding="utf-8"))
    scripts = pkg_data.get("scripts", {})

    assert "lint" in scripts, (
        "Script 'lint' must be defined in frontend/package.json "
        "(e.g. 'eslint . && prettier --check .')"
    )

    res_lint = subprocess.run(
        [npm_bin, "run", "lint"],
        cwd=FRONTEND_DIR,
        capture_output=True,
        text=True,
        shell=(sys.platform == "win32"),
    )
    assert res_lint.returncode == 0, (
        f"npm run lint failed with exit code {res_lint.returncode}:\n"
        f"STDOUT:\n{res_lint.stdout}\nSTDERR:\n{res_lint.stderr}"
    )


# ==============================================================================
# TC-004-03: Unused Import Detection (Ruff F401)
# ==============================================================================
def test_tc_004_03_unused_import_reports_f401():
    """
    TC-004-03: Add unused 'import os' to a backend file, run ruff; verify F401 reported.
    Uses ruff --stdin-filename to safely test the rule without altering working tree.
    """
    uv_bin = _resolve_binary("uv")
    views_py = BACKEND_DIR / "core" / "views.py"
    assert views_py.is_file(), f"core/views.py not found at {views_py}"

    existing_content = views_py.read_text(encoding="utf-8")
    probe_code = "import os\n" + existing_content

    res = subprocess.run(
        [uv_bin, "run", "ruff", "check", "--stdin-filename", "core/views.py", "-"],
        cwd=BACKEND_DIR,
        input=probe_code,
        capture_output=True,
        text=True,
    )

    output = res.stdout + res.stderr
    assert res.returncode != 0, "ruff check must exit non-zero when an unused import is present."
    assert "F401" in output, f"Expected F401 in output:\n{output}"
    assert "imported but unused" in output, (
        f"Expected 'imported but unused' message in output:\n{output}"
    )


# ==============================================================================
# TC-004-04: TypeScript Type Error Detection (TS2322)
# ==============================================================================
def test_tc_004_04_typescript_type_error_reports_ts2322():
    """
    TC-004-04: Verify that a TypeScript type mismatch reports TS2322.
    Uses an ephemeral probe file (frontend/src/__probe_type_error.tsx) in a strict
    try...finally block. Production source files (such as App.tsx) are NEVER touched.
    """
    npm_bin = _require_frontend_deps()

    # Dedicated ephemeral probe path inside frontend/src/ (included in tsconfig.json)
    probe_file = FRONTEND_DIR / "src" / "__probe_type_error.tsx"

    # Pre-test cleanup: ensure no leftover probe from previous interrupted runs
    if probe_file.exists():
        probe_file.unlink(missing_ok=True)

    # Deliberate type error: assigning string to number triggers TS2322.
    # Exporting the variable avoids triggering TS6133 (unused variable).
    probe_content = (
        '// Ephemeral probe for TC-004-04; safe to delete\nexport const x: number = "a";\n'
    )

    try:
        probe_file.write_text(probe_content, encoding="utf-8")
        assert probe_file.is_file(), f"Failed to create ephemeral probe file at {probe_file}"

        res = subprocess.run(
            [npm_bin, "run", "typecheck"],
            cwd=FRONTEND_DIR,
            capture_output=True,
            text=True,
            shell=(sys.platform == "win32"),
        )

        output = res.stdout + res.stderr
        assert res.returncode != 0, (
            "npm run typecheck must fail when a type error is present, but returned 0.\n"
            f"Output:\n{output}"
        )
        assert "TS2322" in output, f"Expected TS2322 error code in output:\n{output}"
    finally:
        # Guarantee strict cleanup of ephemeral probe file
        if probe_file.exists():
            probe_file.unlink(missing_ok=True)

    # Post-check assertion: probe file must not exist on disk
    assert not probe_file.exists(), f"Ephemeral probe file {probe_file} was not cleaned up!"


# ==============================================================================
# CI Workflow Validation (.github/workflows/ci.yml)
# ==============================================================================
def test_ci_workflow_structure():
    """
    Validates that .github/workflows/ci.yml exists, is syntactically sound,
    and contains all required services, steps, triggers, and environment variables.
    Also validates that dependencies (npm ci) are installed before test execution.
    """
    assert CI_WORKFLOW_FILE.is_file(), f"CI workflow file not found at {CI_WORKFLOW_FILE}"

    content = CI_WORKFLOW_FILE.read_text(encoding="utf-8")

    # If PyYAML is available, validate full syntax parsing
    try:
        import yaml

        workflow = yaml.safe_load(content)
        assert isinstance(workflow, dict), "CI workflow must parse to a YAML dictionary"
    except ImportError:
        pass  # PyYAML optional in local dev; structural checks below will still execute

    # 1. Triggers
    assert "push:" in content or "push" in content, "Workflow must trigger on push"
    assert "pull_request:" in content or "pull_request" in content, (
        "Workflow must trigger on pull_request"
    )
    assert "main" in content, "Workflow must include 'main' branch trigger"
    assert "master" in content, "Workflow must include 'master' branch trigger"

    # 2. Service Containers
    assert "postgres:16" in content, "Workflow must include postgres:16 service container"
    assert "redis:7" in content, "Workflow must include redis:7 service container"

    # 3. Runtimes & Setups
    assert "setup-uv" in content or "uv" in content, "Workflow must set up uv"
    assert "3.12" in content, "Workflow must specify Python 3.12"
    assert "setup-node" in content or "node" in content, "Workflow must set up Node.js"
    assert "20" in content or "22" in content, "Workflow must specify Node 20 or 22"

    # 4. Required Backend Steps
    required_backend_commands = [
        "uv sync",
        "uv run ruff check .",
        "uv run ruff format --check .",
        "uv run pytest -q",
    ]
    for cmd in required_backend_commands:
        assert cmd in content, f"CI workflow missing required backend command: '{cmd}'"

    # 5. Required Frontend Steps
    required_frontend_commands = [
        "npm ci",
        "npm run lint",
        "npm run typecheck",
        "npm run test",
    ]
    for cmd in required_frontend_commands:
        assert cmd in content, f"CI workflow missing required frontend command: '{cmd}'"

    # 6. Required Environment Variables
    assert "LLM_PROVIDER" in content, "Workflow must configure LLM_PROVIDER"
    assert "fake" in content, "LLM_PROVIDER must be configured to 'fake'"
    assert "DJANGO_SETTINGS_MODULE" in content, "Workflow must configure DJANGO_SETTINGS_MODULE"
    assert "DATABASE_URL" in content, "Workflow must configure DATABASE_URL"
    assert "REDIS_URL" in content, "Workflow must configure REDIS_URL"

    # 7. Step Ordering Validation
    # npm ci must be executed before uv run pytest -q so that any tests invoking frontend tools
    # or running in environments requiring frontend dependencies succeed on a clean runner.
    npm_ci_pos = content.find("npm ci")
    pytest_pos = content.find("uv run pytest -q")
    if pytest_pos == -1:
        pytest_pos = content.find("pytest")
    assert npm_ci_pos != -1, "CI workflow missing required step: 'npm ci'"
    assert pytest_pos != -1, "CI workflow missing required step: 'pytest'"
    assert npm_ci_pos < pytest_pos, (
        f"Step ordering violation in {CI_WORKFLOW_FILE}: 'npm ci' (index {npm_ci_pos}) must appear "
        f"before 'uv run pytest -q' (index {pytest_pos}) to prevent clean runner deadlocks."
    )


# ==============================================================================
# Makefile Validation (Root Makefile)
# ==============================================================================
def test_makefile_structure():
    """
    Validates that root Makefile exists and defines targets matching CLAUDE.md §5:
    - test (calling pytest and npm run test)
    - lint (calling ruff check/format and npm run lint)
    - format
    - check
    """
    assert MAKEFILE_FILE.is_file(), f"Root Makefile not found at {MAKEFILE_FILE}"

    content = MAKEFILE_FILE.read_text(encoding="utf-8")

    # Check targets are defined
    required_targets = ["test:", "lint:", "format:", "check:"]
    for target in required_targets:
        assert re.search(rf"^{re.escape(target)}", content, re.MULTILINE), (
            f"Makefile missing required target '{target}'"
        )

    # Check CLAUDE.md §5 command mappings in Makefile
    assert "uv run pytest -q" in content, "Makefile must call 'uv run pytest -q'"
    assert "npm run test" in content, "Makefile must call 'npm run test'"
    assert "uv run ruff check ." in content, "Makefile must call 'uv run ruff check .'"
    assert "uv run ruff format --check ." in content, (
        "Makefile must call 'uv run ruff format --check .'"
    )
    assert "npm run lint" in content, "Makefile must call 'npm run lint'"
    assert "npm run typecheck" in content, "Makefile must call 'npm run typecheck'"
