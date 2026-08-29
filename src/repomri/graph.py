from __future__ import annotations

from pathlib import PurePosixPath

from .model import FileInfo

JS_EXTS = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".vue", ".svelte")
PY_EXTS = (".py", ".pyi")


def _normalize(path: str) -> str:
    parts: list[str] = []
    for part in path.replace("\\", "/").split("/"):
        if part in {"", "."}:
            continue
        if part == "..":
            if parts:
                parts.pop()
            continue
        parts.append(part)
    return "/".join(parts)


def _candidate_paths(importer: str, target: str, language: str) -> list[str]:
    current = PurePosixPath(importer).parent
    candidates: list[str] = []

    if language == "Python":
        level = len(target) - len(target.lstrip("."))
        module = target.lstrip(".")
        base = current if level else PurePosixPath("")
        if level:
            for _ in range(level - 1):
                base = base.parent
        if module:
            rel = base / PurePosixPath(*module.split("."))
            candidates.extend(rel.as_posix() + ext for ext in PY_EXTS)
            candidates.extend((rel / name).as_posix() for name in ("__init__.py", "__init__.pyi"))
        return candidates

    if language in {"JavaScript", "TypeScript", "Vue", "Svelte"} and target.startswith("."):
        rel = current / target
        raw = rel.as_posix()
        if PurePosixPath(raw).suffix:
            candidates.append(raw)
        else:
            candidates.extend(raw + ext for ext in JS_EXTS)
            candidates.extend((rel / ("index" + ext)).as_posix() for ext in JS_EXTS)
        return candidates

    if language == "Rust":
        # scanner normalizes crate/self/super prefixes. For plain `mod foo;`
        # and the common `crate::foo` shape, these candidates cover typical layouts.
        rel = current / target
        raw = rel.as_posix()
        candidates.extend((raw + ".rs", (rel / "mod.rs").as_posix()))
    return candidates


def build_dependency_graph(files: list[FileInfo]) -> dict[str, set[str]]:
    known = {f.path for f in files}
    graph: dict[str, set[str]] = {f.path: set() for f in files}
    by_path = {f.path: f for f in files}

    def resolve_known(candidate: str) -> str | None:
        normalized = _normalize(candidate)
        if normalized in known:
            return normalized
        suffix = "/" + normalized
        matches = [path for path in known if path.endswith(suffix)]
        return matches[0] if len(matches) == 1 else None

    for file in files:
        for imported in file.imports:
            for candidate in _candidate_paths(file.path, imported, file.language):
                resolved = resolve_known(candidate)
                if resolved is not None and resolved != file.path:
                    graph[file.path].add(resolved)
                    break

    incoming = {path: 0 for path in graph}
    for source, targets in graph.items():
        by_path[source].local_dependencies = sorted(targets)
        by_path[source].outgoing = len(targets)
        for target in targets:
            incoming[target] += 1
    for path, count in incoming.items():
        by_path[path].incoming = count
    return graph


def strongly_connected_components(graph: dict[str, set[str]]) -> list[list[str]]:
    """Return dependency cycles with an iterative Kosaraju traversal."""
    visited: set[str] = set()
    finish_order: list[str] = []

    for start in graph:
        if start in visited:
            continue
        visited.add(start)
        stack: list[tuple[str, object]] = [(start, iter(sorted(graph.get(start, ()))))]
        while stack:
            node, neighbors = stack[-1]
            try:
                neighbor = next(neighbors)  # type: ignore[arg-type]
            except StopIteration:
                finish_order.append(node)
                stack.pop()
                continue
            if neighbor not in visited:
                visited.add(neighbor)
                stack.append((neighbor, iter(sorted(graph.get(neighbor, ())))))

    reverse: dict[str, set[str]] = {node: set() for node in graph}
    for source, targets in graph.items():
        for target in targets:
            reverse.setdefault(target, set()).add(source)

    seen: set[str] = set()
    result: list[list[str]] = []
    for start in reversed(finish_order):
        if start in seen:
            continue
        component: list[str] = []
        stack = [start]
        seen.add(start)
        while stack:
            node = stack.pop()
            component.append(node)
            for neighbor in reverse.get(node, ()):
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        if len(component) > 1:
            result.append(sorted(component))

    return sorted(result, key=lambda c: (-len(c), c))
