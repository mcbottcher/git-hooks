import subprocess
import sys
from pathlib import Path


HOOK = Path(__file__).parent.parent.joinpath("check-github-actions-pins.py")
FIXTURES = Path(__file__).parent.joinpath("fixtures", "github-actions-pins")


def run_hook(*files: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HOOK), *(str(f) for f in files)],
        capture_output=True,
        text=True,
    )


def test_all_hashes_passes():
    result = run_hook(FIXTURES / "all_hashes.yaml")
    assert result.returncode == 0


def test_local_action_ignored():
    result = run_hook(FIXTURES / "all_hashes.yaml")
    assert result.returncode == 0
    assert result.stdout == ""


def test_all_tags_fails():
    result = run_hook(FIXTURES / "all_tags.yaml")
    assert result.returncode == 1


def test_all_tags_reports_each_violation():
    result = run_hook(FIXTURES / "all_tags.yaml")
    assert "actions/checkout" in result.stdout
    assert "actions/setup-python" in result.stdout
    assert "github/codeql-action/analyze" in result.stdout


def test_all_tags_includes_security_message():
    result = run_hook(FIXTURES / "all_tags.yaml")
    assert "SECURITY" in result.stdout


def test_mixed_fails():
    result = run_hook(FIXTURES / "mixed.yaml")
    assert result.returncode == 1


def test_mixed_only_reports_bad_refs():
    result = run_hook(FIXTURES / "mixed.yaml")
    assert "v5.1.0" in result.stdout
    assert "main" in result.stdout


def test_mixed_ignores_local_and_docker():
    result = run_hook(FIXTURES / "mixed.yaml")
    assert "./local-action" not in result.stdout
    assert "docker://" not in result.stdout


def test_multiple_files_all_clean():
    result = run_hook(FIXTURES / "all_hashes.yaml", FIXTURES / "all_hashes.yaml")
    assert result.returncode == 0


def test_multiple_files_one_bad():
    result = run_hook(FIXTURES / "all_hashes.yaml", FIXTURES / "all_tags.yaml")
    assert result.returncode == 1
