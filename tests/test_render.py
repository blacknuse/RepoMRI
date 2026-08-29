import json
import re
from pathlib import Path

from repomri.analyzer import analyze
from repomri.render import render_html


def embedded_payload(page: str) -> str:
    match = re.search(r'<script type="application/json" id="repomri-data">(.*?)</script>', page, re.S)
    assert match is not None
    return match.group(1)


def test_embedded_report_payload_is_valid_json(tmp_path: Path):
    (tmp_path / "main.py").write_text("VALUE = 1\n", encoding="utf-8")
    report = analyze(tmp_path, "sample")
    payload = embedded_payload(render_html(report))
    assert json.loads(payload)["name"] == "sample"


def test_embedded_payload_cannot_close_script_tag(tmp_path: Path):
    (tmp_path / "main.py").write_text("VALUE = 1\n", encoding="utf-8")
    report = analyze(tmp_path, "</script><script>alert(1)</script>")
    page = render_html(report)
    payload = embedded_payload(page)
    assert "</script>" not in payload.lower()
    assert json.loads(payload)["name"] == "</script><script>alert(1)</script>"
