import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE_MAIN = ROOT / "src" / "repomri" / "__main__.py"
RUNNER = ROOT / "run.py"


def run_python(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        cwd=cwd,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        timeout=30,
    )


def test_direct_package_main_can_run_without_package_context():
    proc = run_python(str(PACKAGE_MAIN), "--version", cwd=PACKAGE_MAIN.parent)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "RepoMRI 0.2.1"


def test_checkout_runner_works_without_installing_package():
    proc = run_python(str(RUNNER), "--version", cwd=ROOT)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "RepoMRI 0.2.1"


def test_direct_package_main_can_scan_current_directory(tmp_path: Path):
    (tmp_path / "main.py").write_text("print('ok')\n", encoding="utf-8")
    proc = run_python(str(PACKAGE_MAIN), str(tmp_path), cwd=PACKAGE_MAIN.parent)
    assert proc.returncode == 0, proc.stderr
    assert "REPOSITORY MRI" in proc.stdout
    assert "main.py" in proc.stdout or "Modules" in proc.stdout
