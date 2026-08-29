from pathlib import Path

from repomri.analyzer import analyze
from repomri.render import render_html


def test_analyze_small_python_repo(tmp_path: Path):
    pkg = tmp_path / "demo"
    pkg.mkdir()
    (pkg / "main.py").write_text("from demo import worker\nworker.run()\n", encoding="utf-8")
    (pkg / "worker.py").write_text("def run():\n    return 42\n", encoding="utf-8")
    (pkg / "orphan.py").write_text("VALUE = 1\n", encoding="utf-8")

    report = analyze(tmp_path, "demo")

    assert report.module_count == 3
    assert "demo/main.py" in report.entrypoints
    assert "demo/orphan.py" in report.dead_module_candidates
    assert report.languages["Python"] > 0


def test_html_is_standalone_document(tmp_path: Path):
    (tmp_path / "main.py").write_text("print('hello')\n", encoding="utf-8")
    report = analyze(tmp_path, "sample")
    html = render_html(report)
    assert "<!doctype html>" in html.lower()
    assert "Repository MRI" in html
    assert "<svg" in html
    assert "https://" not in html
