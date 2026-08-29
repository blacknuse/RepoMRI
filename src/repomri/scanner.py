from __future__ import annotations

import ast
import re
from collections import Counter
from pathlib import Path

from .languages import language_for
from .model import FileInfo

IGNORED_DIRS = {
    ".git", ".hg", ".svn", ".idea", ".vscode", "node_modules", "vendor",
    ".venv", "venv", "env", "dist", "build", "target", "coverage",
    ".next", ".nuxt", ".cache", "__pycache__", ".pytest_cache", ".mypy_cache",
    ".ruff_cache", ".tox", ".nox",
}

MAX_TEXT_BYTES = 2_000_000
JS_IMPORT_RE = re.compile(
    r"(?:import\s+(?:[^'\"]+?\s+from\s+)?|export\s+[^'\"]*?\s+from\s+|require\s*\(|import\s*\()\s*['\"]([^'\"]+)['\"]"
)
RUST_MOD_RE = re.compile(r"^\s*(?:pub\s+)?mod\s+([A-Za-z_][A-Za-z0-9_]*)\s*;", re.MULTILINE)
RUST_USE_RE = re.compile(r"^\s*use\s+(?:crate|self)::([^;]+);", re.MULTILINE)


def iter_source_files(root: Path):
    for path in root.rglob("*"):
        try:
            if not path.is_file():
                continue
            relative = path.relative_to(root)
            if any(part in IGNORED_DIRS for part in relative.parts):
                continue
            language = language_for(path)
            if language is None:
                continue
            size = path.stat().st_size
            if size > MAX_TEXT_BYTES:
                continue
        except OSError:
            continue
        yield path, relative, language, size


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _python_imports(text: str) -> tuple[list[str], bool]:
    imports: list[str] = []
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return imports, False
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            dots = "." * node.level
            base = dots + (node.module or "")
            if base:
                imports.append(base)
            for alias in node.names:
                if alias.name == "*":
                    continue
                imports.append(f"{base}.{alias.name}" if node.module else f"{dots}{alias.name}")
    return imports, True


def _imports_for(language: str, text: str) -> tuple[list[str], bool]:
    if language == "Python":
        return _python_imports(text)
    if language in {"JavaScript", "TypeScript", "Vue", "Svelte"}:
        return JS_IMPORT_RE.findall(text), True
    if language == "Rust":
        mods = RUST_MOD_RE.findall(text)
        uses = [m.replace("::", "/") for m in RUST_USE_RE.findall(text)]
        return mods + uses, True
    return [], True


def _smells(language: str, text: str, line_count: int) -> list[str]:
    found: list[str] = []
    if line_count >= 900:
        found.append("very large source file")
    elif line_count >= 500:
        found.append("large source file")

    if re.search(r"\b(?:TODO|FIXME)\b", text, flags=re.IGNORECASE):
        found.append("contains TODO/FIXME")

    if language == "Python":
        if re.search(r"except\s*:\s*(?:\n\s*)?(?:pass|continue|$)", text):
            found.append("bare exception handler")
        if re.search(r"\b(?:eval|exec)\s*\(", text):
            found.append("dynamic code execution")
    elif language in {"JavaScript", "TypeScript"}:
        if re.search(r"\beval\s*\(", text):
            found.append("dynamic code execution")
        if "@ts-ignore" in text:
            found.append("contains @ts-ignore")
    return found


def scan(root: Path) -> tuple[list[FileInfo], dict[str, int]]:
    files: list[FileInfo] = []
    language_counts: Counter[str] = Counter()
    for path, relative, language, size in iter_source_files(root):
        text = _read_text(path)
        if text is None:
            continue
        lines = len(text.splitlines())
        imports, parsed = _imports_for(language, text)
        smells = _smells(language, text, lines)
        if not parsed:
            smells.append("syntax could not be parsed")
        info = FileInfo(
            path=relative.as_posix(),
            language=language,
            lines=lines,
            size=size,
            imports=imports,
            smells=smells,
        )
        files.append(info)
        language_counts[language] += lines
    files.sort(key=lambda f: f.path)
    return files, dict(language_counts.most_common())
