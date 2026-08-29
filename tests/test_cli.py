import json
from pathlib import Path

from repomri.cli import main


def test_cli_writes_json_and_html(tmp_path: Path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "main.py").write_text("print('ok')\n", encoding="utf-8")
    json_path = tmp_path / "out" / "report.json"
    html_path = tmp_path / "out" / "report.html"

    assert main([str(repo), "--json", str(json_path), "--html", str(html_path)]) == 0
    assert json.loads(json_path.read_text(encoding="utf-8"))["name"] == "repo"
    assert "<!doctype html>" in html_path.read_text(encoding="utf-8").lower()


def test_cli_rejects_bad_depth(tmp_path: Path, capsys):
    assert main([str(tmp_path), "--depth", "0"]) == 2
    assert "positive integer" in capsys.readouterr().err
