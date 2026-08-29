from __future__ import annotations

import html
import json
import math
from pathlib import Path

from .model import RepoReport


def human_bytes(value: int) -> str:
    units = ["B", "KB", "MB", "GB"]
    size = float(value)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{value} B"


def _dependency_svg(report: RepoReport, width: int = 1040, height: int = 600) -> str:
    files = sorted(report.files, key=lambda f: (-(f.incoming + f.outgoing), f.path))[:50]
    if not files:
        return '<div class="empty">No dependency graph to draw.</div>'
    selected = {f.path for f in files}
    cx, cy = width / 2, height / 2
    radius = min(width, height) * 0.38
    positions: dict[str, tuple[float, float]] = {}
    for i, file in enumerate(files):
        angle = (2 * math.pi * i / len(files)) - math.pi / 2
        positions[file.path] = (cx + radius * math.cos(angle), cy + radius * math.sin(angle))

    edge_parts: list[str] = []
    node_parts: list[str] = []
    for file in files:
        x1, y1 = positions[file.path]
        for dep in file.local_dependencies:
            if dep not in selected:
                continue
            x2, y2 = positions[dep]
            edge_parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="edge" />'
            )
    for file in files:
        x, y = positions[file.path]
        label = html.escape(Path(file.path).name)
        title = html.escape(file.path)
        r = min(15, 5 + file.incoming * 1.5)
        node_parts.append(
            f'<g><title>{title}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" class="node" />'
            f'<text x="{x:.1f}" y="{y + r + 13:.1f}" text-anchor="middle">{label}</text></g>'
        )
    return f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Dependency graph">{"".join(edge_parts)}{"".join(node_parts)}</svg>'


def render_html(report: RepoReport) -> str:
    def esc(value: object) -> str:
        return html.escape(str(value))

    metrics = [
        ("Modules", report.module_count),
        ("Lines", f"{report.total_lines:,}"),
        ("Cycles", len(report.circular_dependencies)),
        ("Dead candidates", len(report.dead_module_candidates)),
        ("Commits", report.git_commits if report.git_commits is not None else "—"),
        ("Contributors", report.git_contributors if report.git_contributors is not None else "—"),
    ]
    metrics_html = "".join(
        f'<div class="metric"><span>{esc(label)}</span><strong>{esc(value)}</strong></div>' for label, value in metrics
    )
    languages_html = "".join(
        f'<tr><td>{esc(lang)}</td><td>{lines:,}</td><td>{(lines / report.total_lines * 100 if report.total_lines else 0):.1f}%</td></tr>'
        for lang, lines in report.languages.items()
    ) or '<tr><td colspan="3">No supported files.</td></tr>'

    hot_map = {p: i + 1 for i, p in enumerate(report.hot_files)}
    file_rows = []
    for f in sorted(report.files, key=lambda x: (hot_map.get(x.path, 9999), -x.git_changes, x.path)):
        flags = ", ".join(f.smells) if f.smells else ""
        file_rows.append(
            "<tr>"
            f"<td><code>{esc(f.path)}</code></td><td>{esc(f.language)}</td><td>{f.lines:,}</td>"
            f"<td>{f.incoming}</td><td>{f.outgoing}</td><td>{f.git_changes}</td><td>{esc(flags)}</td>"
            "</tr>"
        )

    cycles_html = "".join(
        '<li>' + " → ".join(f"<code>{esc(p)}</code>" for p in cycle) + '</li>'
        for cycle in report.circular_dependencies[:20]
    ) or '<li class="muted">None detected in supported import graphs.</li>'
    dead_html = "".join(f'<li><code>{esc(p)}</code></li>' for p in report.dead_module_candidates[:30]) or '<li class="muted">None.</li>'
    entries_html = "".join(f'<li><code>{esc(p)}</code></li>' for p in report.entrypoints) or '<li class="muted">No conventional entrypoint found.</li>'
    warnings_html = "".join(f'<div class="warning">{esc(w)}</div>' for w in report.warnings)

    payload = (
        json.dumps(report.to_dict(), ensure_ascii=False)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    graph = _dependency_svg(report)

    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(report.name)} · RepoMRI</title>
<style>
:root {{ color-scheme: dark; --bg:#0b0e14; --panel:#111620; --panel2:#151b26; --text:#e8edf5; --muted:#8994a7; --line:#242d3d; --accent:#7dd3fc; --warn:#fbbf24; }}
* {{ box-sizing:border-box }}
body {{ margin:0; font:14px/1.55 ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; background:var(--bg); color:var(--text) }}
main {{ max-width:1180px; margin:0 auto; padding:48px 24px 80px }}
header {{ display:flex; justify-content:space-between; gap:24px; align-items:flex-end; margin-bottom:30px }}
h1 {{ font-size:38px; margin:0; letter-spacing:-.04em }}
.eyebrow {{ color:var(--accent); text-transform:uppercase; font-size:12px; letter-spacing:.14em; font-weight:700 }}
.sub {{ color:var(--muted); max-width:720px; margin-top:7px }}
.metrics {{ display:grid; grid-template-columns:repeat(6,1fr); gap:10px; margin:22px 0 32px }}
.metric {{ background:var(--panel); border:1px solid var(--line); padding:16px; border-radius:12px }}
.metric span {{ display:block; color:var(--muted); font-size:12px }} .metric strong {{ display:block; margin-top:5px; font-size:23px }}
.grid {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-bottom:16px }}
.card {{ background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:20px; overflow:hidden }}
.card h2 {{ font-size:15px; margin:0 0 14px }}
.full {{ grid-column:1/-1 }}
table {{ width:100%; border-collapse:collapse }} th,td {{ text-align:left; padding:9px 10px; border-bottom:1px solid var(--line); vertical-align:top }} th {{ color:var(--muted); font-size:12px; font-weight:600 }}
code {{ font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px }}
ul {{ margin:0; padding-left:20px }} li {{ margin:6px 0 }} .muted {{ color:var(--muted) }}
.warning {{ border:1px solid #5d4813; background:#211b0b; color:#fde68a; padding:10px 12px; border-radius:10px; margin:8px 0 }}
svg {{ width:100%; min-height:440px; background:var(--panel2); border-radius:10px }} .edge {{ stroke:#334155; stroke-width:1 }} .node {{ fill:#7dd3fc; stroke:#0b0e14; stroke-width:2 }} svg text {{ fill:#94a3b8; font-size:9px }}
.scroll {{ overflow:auto; max-height:620px }}
footer {{ margin-top:26px; color:var(--muted); font-size:12px }}
@media(max-width:900px) {{ .metrics {{ grid-template-columns:repeat(2,1fr) }} .grid {{ grid-template-columns:1fr }} .full {{ grid-column:auto }} header {{ display:block }} }}
</style>
</head>
<body><main>
<header><div><div class="eyebrow">Repository MRI</div><h1>{esc(report.name)}</h1><div class="sub">A static snapshot of source structure, local dependency edges, Git activity, and maintenance signals.</div></div><div class="sub">Generated {esc(report.generated_at)}</div></header>
{warnings_html}
<section class="metrics">{metrics_html}</section>
<section class="grid">
<div class="card"><h2>Languages</h2><table><thead><tr><th>Language</th><th>Lines</th><th>Share</th></tr></thead><tbody>{languages_html}</tbody></table></div>
<div class="card"><h2>Entrypoints</h2><ul>{entries_html}</ul></div>
<div class="card full"><h2>Dependency map <span class="muted">(top 50 connected files)</span></h2>{graph}</div>
<div class="card"><h2>Circular dependencies</h2><ul>{cycles_html}</ul></div>
<div class="card"><h2>Dead module candidates</h2><ul>{dead_html}</ul></div>
<div class="card full"><h2>Source inventory</h2><div class="scroll"><table><thead><tr><th>File</th><th>Language</th><th>Lines</th><th>In</th><th>Out</th><th>Git changes</th><th>Signals</th></tr></thead><tbody>{''.join(file_rows)}</tbody></table></div></div>
</section>
<footer>RepoMRI reports are heuristics, not proof. Dead-code and architecture findings should be verified against runtime behavior and framework conventions.</footer>
<script type="application/json" id="repomri-data">{payload}</script>
</main></body></html>'''
