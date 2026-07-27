#!/usr/bin/env python3
"""Small, dependency-free helpers used by the upstream sync workflow and tests."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Iterable


SECURITY_FILE_RE = re.compile(
    r"(?:^|/)(?:security|auth|permissions|secrets|cloud|oauth|relay|telemetry|"
    r"updater|tauri|Cargo\.toml|Cargo\.lock|package\.json|package-lock\.json|"
    r"pyproject\.toml|\.github/workflows)(?:/|$)|(?:^|/)(?:config\.py|cloud\.py|"
    r"secrets\.py|tauri\.conf\.json)$",
    re.IGNORECASE,
)


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def is_clean_mirror(repo: Path, mirror_ref: str, upstream_ref: str) -> bool:
    """Return true when the mirror is equal to or an ancestor of upstream.

    A mirror commit that is not reachable from the fetched upstream default branch
    is fork contamination, even if it was created from an older upstream commit.
    """

    result = _git(repo, "merge-base", "--is-ancestor", mirror_ref, upstream_ref)
    return result.returncode == 0


def changed_files(repo: Path, base_ref: str, upstream_ref: str) -> list[str]:
    result = _git(repo, "diff", "--name-only", f"{base_ref}...{upstream_ref}")
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git diff failed")
    return [line for line in result.stdout.splitlines() if line]


def read_touchpoint_paths(path: Path) -> set[str]:
    """Read the intentionally small path subset of FORK_TOUCHPOINTS.yml."""

    paths: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r'\s*-?\s*path:\s*["\']?([^"\'#]+?)["\']?\s*$', line)
        if match:
            paths.add(match.group(1).strip())
    return paths


def sensitive_files(files: Iterable[str]) -> list[str]:
    return sorted({path for path in files if SECURITY_FILE_RE.search(path)})


def conflict_probe(repo: Path, base_ref: str, upstream_ref: str) -> tuple[bool, str]:
    """Probe a merge without changing the worktree."""

    result = _git(repo, "merge-tree", "--write-tree", base_ref, upstream_ref)
    output = (result.stdout + result.stderr).strip()
    conflict = result.returncode != 0 or "CONFLICT" in output.upper()
    return conflict, output


def report(repo: Path, base_ref: str, upstream_ref: str, touchpoints: Path) -> dict[str, object]:
    files = changed_files(repo, base_ref, upstream_ref)
    registered = read_touchpoint_paths(touchpoints)
    return {
        "changed_files": files,
        "changed_file_count": len(files),
        "fork_touchpoints_affected": sorted(set(files) & registered),
        "security_sensitive_files": sensitive_files(files),
        "conflicts": conflict_probe(repo, base_ref, upstream_ref)[0],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--base", required=True)
    parser.add_argument("--upstream", required=True)
    parser.add_argument("--touchpoints", type=Path, default=Path("FORK_TOUCHPOINTS.yml"))
    args = parser.parse_args()
    print(json.dumps(report(args.repo, args.base, args.upstream, args.touchpoints), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
