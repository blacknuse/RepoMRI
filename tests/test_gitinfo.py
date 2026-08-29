import shutil
import subprocess
from pathlib import Path

import pytest

from repomri.analyzer import analyze


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")
def test_git_history_is_attached_to_files(tmp_path: Path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.email", "dev@example.com"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.name", "Dev"], check=True)

    pkg = tmp_path / "demo"
    pkg.mkdir()
    target = pkg / "service.py"
    target.write_text("VALUE = 1\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "initial"], check=True)

    target.write_text("VALUE = 2\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "change service"], check=True)

    report = analyze(tmp_path, "demo")
    service = next(file for file in report.files if file.path == "demo/service.py")

    assert report.git_commits == 2
    assert report.git_contributors == 1
    assert service.git_changes == 2
    assert service.contributors == 1


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")
def test_unicode_filename_git_history_matches_scanned_file(tmp_path: Path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.email", "dev@example.com"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.name", "Dev"], check=True)

    target = tmp_path / "한글모듈.py"
    target.write_text("VALUE = 1\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "add unicode file"], check=True)

    report = analyze(tmp_path, "unicode")
    item = next(file for file in report.files if file.path == "한글모듈.py")
    assert item.git_changes == 1
    assert item.contributors == 1


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")
def test_git_history_matches_when_scanning_repository_subdirectory(tmp_path: Path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.email", "dev@example.com"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.name", "Dev"], check=True)

    app = tmp_path / "app"
    other = tmp_path / "other"
    app.mkdir()
    other.mkdir()
    target = app / "main.py"
    target.write_text("VALUE = 1\n", encoding="utf-8")
    (other / "outside.py").write_text("VALUE = 1\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "initial"], check=True)

    (other / "outside.py").write_text("VALUE = 2\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "outside only"], check=True)

    target.write_text("VALUE = 2\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "app change"], check=True)

    report = analyze(app, "app")
    item = next(file for file in report.files if file.path == "main.py")

    assert report.git_commits == 2
    assert report.git_contributors == 1
    assert item.git_changes == 2
