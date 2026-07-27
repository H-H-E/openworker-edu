from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from scripts.fork_sync_policy import (
    conflict_probe,
    is_clean_mirror,
    read_touchpoint_paths,
    sensitive_files,
)


def _git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "fixture"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "fixture@example.invalid")
    _git(repo, "config", "user.name", "Fork fixture")
    (repo / "README").write_text("base\n", encoding="utf-8")
    _git(repo, "add", "README")
    _git(repo, "commit", "-qm", "base")
    return repo


def test_mirror_equal_and_fast_forward_are_clean(tmp_path: Path):
    repo = _repo(tmp_path)
    base = _git(repo, "rev-parse", "HEAD")
    _git(repo, "branch", "mirror", base)
    (repo / "README").write_text("upstream change\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "upstream change")
    upstream = _git(repo, "rev-parse", "HEAD")
    _git(repo, "branch", "upstream", upstream)

    assert is_clean_mirror(repo, "mirror", "upstream")
    assert is_clean_mirror(repo, "upstream", "upstream")


def test_mirror_rejects_fork_only_commit(tmp_path: Path):
    repo = _repo(tmp_path)
    _git(repo, "branch", "upstream", "HEAD")
    (repo / "EDUCATOR").write_text("fork-only\n", encoding="utf-8")
    _git(repo, "add", "EDUCATOR")
    _git(repo, "commit", "-qm", "contamination")
    _git(repo, "branch", "mirror", "HEAD")

    assert not is_clean_mirror(repo, "mirror", "upstream")


def test_sensitive_files_and_touchpoints_are_classified(tmp_path: Path):
    touchpoints = tmp_path / "FORK_TOUCHPOINTS.yml"
    touchpoints.write_text("touchpoints:\n  - path: coworker/config.py\n", encoding="utf-8")
    assert read_touchpoint_paths(touchpoints) == {"coworker/config.py"}
    assert sensitive_files(
        ["coworker/config.py", "README.md", "surfaces/gui/src/App.tsx"]
    ) == ["coworker/config.py"]


def test_conflict_probe_does_not_modify_fixture(tmp_path: Path):
    repo = _repo(tmp_path)
    _git(repo, "branch", "upstream", "HEAD")
    (repo / "README").write_text("fork\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "fork")
    _git(repo, "branch", "fork", "HEAD")
    _git(repo, "switch", "upstream")
    (repo / "README").write_text("upstream\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "upstream")
    before = _git(repo, "status", "--porcelain")
    conflict, output = conflict_probe(repo, "fork", "upstream")
    assert conflict
    assert output
    assert _git(repo, "status", "--porcelain") == before
