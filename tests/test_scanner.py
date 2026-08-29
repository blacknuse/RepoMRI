from pathlib import Path

from repomri.scanner import scan


def test_scanner_ignores_node_modules_and_counts_lines_correctly(tmp_path: Path):
    (tmp_path / "app.py").write_text("import json\n", encoding="utf-8")
    ignored = tmp_path / "node_modules"
    ignored.mkdir()
    (ignored / "x.js").write_text("console.log('x')\n", encoding="utf-8")

    files, languages = scan(tmp_path)
    assert [f.path for f in files] == ["app.py"]
    assert files[0].lines == 1
    assert languages == {"Python": 1}


def test_empty_file_has_zero_lines(tmp_path: Path):
    (tmp_path / "empty.py").write_text("", encoding="utf-8")
    files, _ = scan(tmp_path)
    assert files[0].lines == 0


def test_python_syntax_error_is_visible_not_silent(tmp_path: Path):
    (tmp_path / "broken.py").write_text("def nope(:\n", encoding="utf-8")
    files, _ = scan(tmp_path)
    assert "syntax could not be parsed" in files[0].smells


def test_js_export_from_is_detected(tmp_path: Path):
    (tmp_path / "index.ts").write_text("export { value } from './value'\n", encoding="utf-8")
    (tmp_path / "value.ts").write_text("export const value = 1\n", encoding="utf-8")
    files, _ = scan(tmp_path)
    index = next(f for f in files if f.path == "index.ts")
    assert "./value" in index.imports
