from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class FileInfo:
    path: str
    language: str
    lines: int
    size: int
    imports: list[str] = field(default_factory=list)
    local_dependencies: list[str] = field(default_factory=list)
    incoming: int = 0
    outgoing: int = 0
    git_changes: int = 0
    last_touched: str | None = None
    contributors: int = 0
    smells: list[str] = field(default_factory=list)


@dataclass(slots=True)
class RepoReport:
    name: str
    root: str
    generated_at: str
    files: list[FileInfo]
    languages: dict[str, int]
    entrypoints: list[str]
    circular_dependencies: list[list[str]]
    dead_module_candidates: list[str]
    hot_files: list[str]
    total_lines: int
    total_size: int
    git_commits: int | None
    git_contributors: int | None
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def module_count(self) -> int:
        return len(self.files)

    @property
    def smell_count(self) -> int:
        return sum(len(f.smells) for f in self.files)
