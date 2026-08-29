from __future__ import annotations

import shutil
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class GitSummary:
    commits: int | None
    contributors: int | None
    file_changes: dict[str, int]
    last_touched: dict[str, str]
    file_contributors: dict[str, int]
    warning: str | None = None


def _run(root: Path, *args: str, timeout: int = 30) -> subprocess.CompletedProcess[str] | None:
    if shutil.which("git") is None:
        return None
    try:
        return subprocess.run(
            ["git", "-c", "core.quotepath=false", "-C", str(root), *args],
            text=True,
            encoding="utf-8",
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def analyze_git(root: Path) -> GitSummary:
    probe = _run(root, "rev-parse", "--is-inside-work-tree")
    if probe is None:
        return GitSummary(None, None, {}, {}, {}, "Git executable not available")
    if probe.returncode != 0 or probe.stdout.strip() != "true":
        return GitSummary(None, None, {}, {}, {}, "Git history not available")

    # Scope history to the selected directory. This matters when RepoMRI is run
    # against a subdirectory inside a larger Git worktree.
    commit_proc = _run(root, "rev-list", "--count", "HEAD", "--", ".")
    commits = None
    if commit_proc is not None and commit_proc.returncode == 0:
        value = commit_proc.stdout.strip()
        if value.isdigit():
            commits = int(value)

    authors_proc = _run(root, "log", "--format=%aN <%aE>", "--", ".")
    contributors = None
    if authors_proc is not None and authors_proc.returncode == 0:
        contributors = len({line.strip() for line in authors_proc.stdout.splitlines() if line.strip()})

    log_proc = _run(
        root,
        "log",
        "--relative",
        "--date=short",
        "--format=@@%ad%x09%aN <%aE>",
        "--name-only",
        "--",
        ".",
    )
    if log_proc is None or log_proc.returncode != 0:
        warning = "Git repository has no readable commit history" if commits is None else "Could not read per-file Git history"
        return GitSummary(commits, contributors, {}, {}, {}, warning)

    changes: Counter[str] = Counter()
    last_touched: dict[str, str] = {}
    file_authors: defaultdict[str, set[str]] = defaultdict(set)
    current_date = ""
    current_author = ""

    for raw in log_proc.stdout.splitlines():
        if not raw:
            continue
        if raw.startswith("@@") and "\t" in raw:
            current_date, current_author = (raw[2:].split("\t", 1) + [""])[:2]
            continue
        path = raw.replace("\\", "/")
        changes[path] += 1
        last_touched.setdefault(path, current_date)
        if current_author:
            file_authors[path].add(current_author)

    return GitSummary(
        commits,
        contributors,
        dict(changes),
        last_touched,
        {path: len(authors) for path, authors in file_authors.items()},
    )
