from __future__ import annotations

from pathlib import PurePosixPath

from .model import FileInfo

ENTRY_NAMES = {
    "main.py", "app.py", "cli.py", "server.py", "manage.py", "wsgi.py", "asgi.py",
    "index.js", "index.ts", "index.tsx", "server.js", "server.ts", "main.rs", "main.go",
}


def find_entrypoints(files: list[FileInfo]) -> list[str]:
    result: list[str] = []
    for file in files:
        name = PurePosixPath(file.path).name.lower()
        parts = set(PurePosixPath(file.path).parts)
        if name in ENTRY_NAMES:
            result.append(file.path)
        elif name.startswith("__main__."):
            result.append(file.path)
        elif "bin" in parts and file.language in {"Python", "JavaScript", "TypeScript", "Go", "Rust"}:
            result.append(file.path)
    return sorted(set(result))


def find_dead_candidates(files: list[FileInfo], entrypoints: list[str]) -> list[str]:
    entries = set(entrypoints)
    result: list[str] = []
    for file in files:
        p = PurePosixPath(file.path)
        lower_parts = {part.lower() for part in p.parts}
        name = p.name.lower()
        if file.path in entries:
            continue
        if file.incoming != 0:
            continue
        if lower_parts & {"tests", "test", "scripts", "examples", "example", "migrations", "benchmarks", "tools"}:
            continue
        if name.startswith(("test_", "conftest", "setup.", "vite.config", "webpack.config", "rollup.config")):
            continue
        if name in {"__init__.py", "mod.rs", "index.ts", "index.js", "index.tsx", "package-info.java"}:
            continue
        result.append(file.path)
    return sorted(result)


def rank_hot_files(files: list[FileInfo], limit: int = 10) -> list[str]:
    if not files:
        return []
    max_changes = max((f.git_changes for f in files), default=0) or 1
    max_lines = max((f.lines for f in files), default=0) or 1

    def score(file: FileInfo) -> float:
        graph_weight = file.incoming * 2.0 + file.outgoing * 0.7
        history_weight = (file.git_changes / max_changes) * 8.0
        size_weight = min(file.lines / max_lines, 1.0) * 1.5
        smell_weight = len(file.smells) * 0.8
        return graph_weight + history_weight + size_weight + smell_weight

    ranked = sorted(files, key=lambda f: (-score(f), f.path))
    return [f.path for f in ranked[:limit] if score(f) > 0]
