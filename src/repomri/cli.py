from __future__ import annotations

import argparse
import json
import os
import sys
import webbrowser
from pathlib import Path

from . import __version__
from .analyzer import analyze
from .render import human_bytes, render_html
from .source import resolve_source

RESET = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[36m"
DIM = "\033[2m"
YELLOW = "\033[33m"


def _supports_unicode() -> bool:
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    try:
        "─█░·→".encode(encoding)
    except (LookupError, UnicodeEncodeError):
        return False
    return True


def _tty() -> bool:
    return sys.stdout.isatty() and os.environ.get("NO_COLOR") is None


def _style(text: str, *codes: str) -> str:
    if not _tty():
        return text
    return "".join(codes) + text + RESET


def _bar(value: int, maximum: int, width: int = 18) -> str:
    unicode_ok = _supports_unicode()
    empty, full, rest = ("·", "█", "░") if unicode_ok else (".", "#", "-")
    if maximum <= 0:
        return empty * width
    filled = round((value / maximum) * width)
    return full * filled + rest * (width - filled)


def print_summary(report) -> None:
    print()
    print(_style("REPOSITORY MRI", BOLD, CYAN), _style(report.name, BOLD))
    print(_style(("─" if _supports_unicode() else "-") * 68, DIM))
    pairs = [
        ("Modules", str(report.module_count)),
        ("Lines", f"{report.total_lines:,}"),
        ("Source size", human_bytes(report.total_size)),
        ("Entrypoints", str(len(report.entrypoints))),
        ("Cycles", str(len(report.circular_dependencies))),
        ("Dead candidates", str(len(report.dead_module_candidates))),
        ("Commits", str(report.git_commits) if report.git_commits is not None else "n/a"),
        ("Contributors", str(report.git_contributors) if report.git_contributors is not None else "n/a"),
    ]
    for i in range(0, len(pairs), 2):
        a, b = pairs[i], pairs[i + 1]
        print(f"{a[0]:<16}{a[1]:<17}{b[0]:<18}{b[1]}")

    if report.languages:
        print("\n" + _style("LANGUAGES", BOLD))
        maximum = max(report.languages.values())
        for lang, lines in list(report.languages.items())[:8]:
            print(f"  {lang:<14} {_bar(lines, maximum)}  {lines:>8,} lines")

    if report.hot_files:
        print("\n" + _style("HOT FILES", BOLD))
        by_path = {f.path: f for f in report.files}
        for i, path in enumerate(report.hot_files[:8], 1):
            f = by_path[path]
            sep = " · " if _supports_unicode() else " | "
            detail = f"{f.git_changes} changes{sep}{f.incoming} in{sep}{f.outgoing} out"
            print(f"  {i:>2}. {path:<46} {_style(detail, DIM)}")

    if report.circular_dependencies:
        print("\n" + _style("CIRCULAR DEPENDENCIES", BOLD, YELLOW))
        for cycle in report.circular_dependencies[:5]:
            arrow = " → " if _supports_unicode() else " -> "
            print("  " + arrow.join(cycle))

    if report.warnings:
        print("\n" + _style("NOTES", BOLD))
        for warning in report.warnings:
            print("  - " + warning)
    print()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repomri",
        description="Inspect a repository's source structure, dependency graph, and Git history.",
    )
    parser.add_argument("source", nargs="?", default=".", help="local path, Git URL, or owner/repository")
    parser.add_argument("--html", metavar="PATH", help="write a standalone HTML report")
    parser.add_argument("--json", dest="json_path", metavar="PATH", help="write raw report data as JSON")
    parser.add_argument("--open", action="store_true", help="open the HTML report after writing it")
    parser.add_argument("--depth", type=int, default=None, help="shallow clone depth for remote repositories")
    parser.add_argument("--version", action="version", version=f"RepoMRI {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    source = None
    try:
        source = resolve_source(args.source, depth=args.depth)
        report = analyze(source.root, source.display_name)
        print_summary(report)

        html_path = Path(args.html).expanduser().resolve() if args.html else None
        if args.open and html_path is None:
            html_path = Path("repomri-report.html").resolve()
        if html_path:
            html_path.parent.mkdir(parents=True, exist_ok=True)
            html_path.write_text(render_html(report), encoding="utf-8")
            print(f"HTML report: {html_path}")
            if args.open:
                webbrowser.open(html_path.as_uri())

        if args.json_path:
            json_path = Path(args.json_path).expanduser().resolve()
            json_path.parent.mkdir(parents=True, exist_ok=True)
            json_path.write_text(json.dumps(report.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"JSON report: {json_path}")
        return 0
    except (ValueError, OSError) as exc:
        print(f"repomri: {exc}", file=sys.stderr)
        return 2
    finally:
        if source is not None:
            source.close()
