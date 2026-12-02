"""
Tests for Milestone 6: US-004 (Lint, format, typecheck and task commands).

Verifies:
- TC-004-01: Backend lint commands exit 0 on clean repository tree.
- TC-004-03: Ruff reports F401 when an unused import is introduced.
"""

import shutil
import subprocess
from pathlib import Path

from django.conf import settings


def _resolve_binary(binary_name: str) -> str:
    """Resolve executable binary path cross-platform."""
    resolved = shutil.which(binary_name)
    return resolved if resolved else binary_name


def test_tc_004_01_backend_lint_clean():
    """
    TC-004-01: Clean backend linting exits 0.
    Runs:
      - uv run ruff check .
      - uv run ruff format --check .
    """
    backend_dir = Path(settings.BASE_DIR)
    uv_bin = _resolve_binary("uv")

    # 1. Check lint
    check_result = subprocess.run(
        [uv_bin, "run", "ruff", "check", "."],
        cwd=backend_dir,
        capture_output=True,
        text=True,
    )
    assert check_result.returncode == 0, (
        f"ruff check failed:\n{check_result.stdout}\n{check_result.stderr}"
    )

    # 2. Check format
    format_result = subprocess.run(
        [uv_bin, "run", "ruff", "format", "--check", "."],
        cwd=backend_dir,
        capture_output=True,
        text=True,
    )
    assert format_result.returncode == 0, (
        f"ruff format --check failed:\n{format_result.stdout}\n{format_result.stderr}"
    )


def test_tc_004_03_unused_import_reports_f401():
    """
    TC-004-03: Add unused `import os` to a file, verify F401 is reported.
    Tests via ruff stdin check with filename simulation.
    """
    backend_dir = Path(settings.BASE_DIR)
    uv_bin = _resolve_binary("uv")
    code_with_unused_import = "import os\nfrom django.db import connection\n"

    result = subprocess.run(
        [uv_bin, "run", "ruff", "check", "--stdin-filename", "core/views.py", "-"],
        cwd=backend_dir,
        input=code_with_unused_import,
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0, "ruff check should fail when unused import is present."
    assert "F401" in result.stdout, f"Expected F401 in output:\n{result.stdout}"
    assert "imported but unused" in result.stdout
