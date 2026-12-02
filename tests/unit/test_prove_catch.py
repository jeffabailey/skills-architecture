"""skills/review-jit-test-gen/scripts/prove-catch.sh: verdicts and restoration."""

import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "skills/review-jit-test-gen/scripts/prove-catch.sh"


def git(repo, *args):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=repo, check=True, capture_output=True, text=True,
    )


def repo_with_change(tmp_path):
    """A repo whose committed src.txt says 'old' and working tree says 'fixed'."""
    git(tmp_path, "init", "-q")
    src = tmp_path / "src.txt"
    src.write_text("old\n")
    git(tmp_path, "add", "src.txt")
    git(tmp_path, "commit", "-q", "-m", "base")
    src.write_text("fixed\n")
    return tmp_path


def prove(repo, *args):
    return subprocess.run(["bash", str(SCRIPT), *args], cwd=repo, capture_output=True, text=True)


def test_catches_when_tests_pass_on_change_and_fail_on_base(tmp_path):
    repo = repo_with_change(tmp_path)

    result = prove(repo, "--file", "src.txt", "--", "grep", "-qx", "fixed", "src.txt")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CATCHES" in result.stdout
    assert (repo / "src.txt").read_text() == "fixed\n", "working tree must be restored"


def test_no_catch_when_tests_pass_on_both(tmp_path):
    repo = repo_with_change(tmp_path)

    result = prove(repo, "--file", "src.txt", "--", "true")

    assert result.returncode == 1
    assert "VERDICT: NO-CATCH" in result.stdout
    assert (repo / "src.txt").read_text() == "fixed\n"


def test_red_when_tests_fail_on_the_change_itself(tmp_path):
    repo = repo_with_change(tmp_path)

    result = prove(repo, "--file", "src.txt", "--", "grep", "-qx", "absent", "src.txt")

    assert result.returncode == 1
    assert "VERDICT: RED" in result.stdout
    assert (repo / "src.txt").read_text() == "fixed\n"


def test_mutant_mode_catches_and_restores(tmp_path):
    repo = repo_with_change(tmp_path)
    git(repo, "add", "src.txt")
    git(repo, "commit", "-q", "-m", "fix")
    (repo / "src.txt").write_text("broken\n")
    patch = git(repo, "diff").stdout
    git(repo, "checkout", "--", "src.txt")
    (tmp_path / "mutant.patch").write_text(patch)

    result = prove(repo, "--mutant", "mutant.patch", "--", "grep", "-qx", "fixed", "src.txt")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CATCHES" in result.stdout
    assert (repo / "src.txt").read_text() == "fixed\n"


def test_file_absent_at_base_is_removed_for_the_broken_run(tmp_path):
    repo = repo_with_change(tmp_path)
    new = repo / "new.txt"
    new.write_text("added\n")

    result = prove(repo, "--file", "new.txt", "--", "test", "-f", "new.txt")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "VERDICT: CATCHES" in result.stdout
    assert new.read_text() == "added\n", "the new file must come back after the run"


def test_usage_error_without_test_command(tmp_path):
    repo = repo_with_change(tmp_path)

    result = prove(repo, "--file", "src.txt")

    assert result.returncode == 2
