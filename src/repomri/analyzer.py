from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .gitinfo import analyze_git
from .graph import build_dependency_graph, strongly_connected_components
from .heuristics import find_dead_candidates, find_entrypoints, rank_hot_files
from .model import RepoReport
from .scanner import scan


def analyze(root: Path, name: str | None = None) -> RepoReport:
    files, languages = scan(root)
    graph = build_dependency_graph(files)
    cycles = strongly_connected_components(graph)
    entrypoints = find_entrypoints(files)

    git = analyze_git(root)
    by_path = {f.path: f for f in files}
    for path, count in git.file_changes.items():
        if path in by_path:
            by_path[path].git_changes = count
            by_path[path].last_touched = git.last_touched.get(path)
            by_path[path].contributors = git.file_contributors.get(path, 0)

    warnings: list[str] = []
    if git.warning:
        warnings.append(git.warning)
    if not files:
        warnings.append("No supported source files found")

    dead = find_dead_candidates(files, entrypoints)
    hot = rank_hot_files(files)

    return RepoReport(
        name=name or root.name,
        root=str(root),
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        files=files,
        languages=languages,
        entrypoints=entrypoints,
        circular_dependencies=cycles,
        dead_module_candidates=dead,
        hot_files=hot,
        total_lines=sum(f.lines for f in files),
        total_size=sum(f.size for f in files),
        git_commits=git.commits,
        git_contributors=git.contributors,
        warnings=warnings,
    )
