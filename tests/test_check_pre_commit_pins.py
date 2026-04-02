import subprocess
import sys
from pathlib import Path

HOOK = Path(__file__).parent.parent.joinpath("check-pre-commit-pins.py")
FIXTURES = Path(__file__).parent.joinpath("fixtures", "pre-commit-pins")


def run_hook(*files: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HOOK), *(str(f) for f in files)],
        capture_output=True,
        text=True,
    )


def test_all_hashes_passes():
    result = run_hook(FIXTURES / "all_hashes.yaml")
    assert result.returncode == 0


def test_all_tags_fails():
    result = run_hook(FIXTURES / "all_tags.yaml")
    assert result.returncode == 1


def test_all_tags_reports_each_violation():
    result = run_hook(FIXTURES / "all_tags.yaml")
    assert "v4.4.0" in result.stdout
    assert "23.12.1" in result.stdout


def test_all_tags_includes_security_message():
    result = run_hook(FIXTURES / "all_tags.yaml")
    assert "SECURITY" in result.stdout


def test_mixed_fails():
    result = run_hook(FIXTURES / "mixed.yaml")
    assert result.returncode == 1


def test_mixed_only_reports_bad_revs():
    result = run_hook(FIXTURES / "mixed.yaml")
    assert "v23.12.1" in result.stdout
    assert "main" in result.stdout
    assert "abc123def456789abc123def456789abc123def4" not in result.stdout


def test_multiple_files_all_clean():
    result = run_hook(FIXTURES / "all_hashes.yaml", FIXTURES / "all_hashes.yaml")
    assert result.returncode == 0


def test_multiple_files_one_bad():
    result = run_hook(FIXTURES / "all_hashes.yaml", FIXTURES / "all_tags.yaml")
    assert result.returncode == 1
