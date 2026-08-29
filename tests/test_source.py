from pathlib import Path

import pytest

from repomri.source import resolve_source


def test_local_directory_resolves(tmp_path: Path):
    source = resolve_source(str(tmp_path))
    try:
        assert source.root == tmp_path.resolve()
    finally:
        source.close()


def test_file_path_is_rejected(tmp_path: Path):
    target = tmp_path / "x.py"
    target.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="expected a directory"):
        resolve_source(str(target))


@pytest.mark.parametrize("depth", [0, -1, -50])
def test_non_positive_depth_is_rejected(tmp_path: Path, depth: int):
    with pytest.raises(ValueError, match="positive integer"):
        resolve_source(str(tmp_path), depth=depth)


def test_remote_display_name_is_preserved():
    from repomri.source import _remote_display_name

    assert _remote_display_name("pallets/flask") == "flask"
    assert _remote_display_name("pallets/flask.git") == "flask"
    assert _remote_display_name("https://github.com/pallets/flask.git") == "flask"
    assert _remote_display_name("git@github.com:pallets/flask.git") == "flask"


def test_github_shorthand_builds_one_git_suffix():
    from repomri.source import _remote_url

    assert _remote_url("pallets/flask") == "https://github.com/pallets/flask.git"
    assert _remote_url("pallets/flask.git") == "https://github.com/pallets/flask.git"
    assert _remote_url("https://github.com/pallets/flask.git") == "https://github.com/pallets/flask.git"
