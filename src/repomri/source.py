from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

GIT_URL_RE = re.compile(r"^(?:https?://|git://|git@|ssh://).+|^[\w.-]+/[\w.-]+$")


@dataclass(slots=True)
class Source:
    root: Path
    display_name: str
    cleanup_dir: Path | None = None

    def close(self) -> None:
        if self.cleanup_dir and self.cleanup_dir.exists():
            shutil.rmtree(self.cleanup_dir, ignore_errors=True)


def _remote_display_name(value: str) -> str:
    cleaned = value.rstrip("/\\")
    tail = re.split(r"[/:]", cleaned)[-1]
    if tail.endswith(".git"):
        tail = tail[:-4]
    return tail or "repository"


def _remote_url(value: str) -> str:
    if re.fullmatch(r"[\w.-]+/[\w.-]+", value):
        suffix = value if value.endswith(".git") else f"{value}.git"
        return f"https://github.com/{suffix}"
    return value


def resolve_source(value: str, depth: int | None = None) -> Source:
    if depth is not None and depth < 1:
        raise ValueError("--depth must be a positive integer")

    local = Path(value).expanduser()
    if local.exists():
        root = local.resolve()
        if root.is_file():
            raise ValueError(f"expected a directory, got file: {root}")
        return Source(root=root, display_name=root.name or str(root))

    if not GIT_URL_RE.fullmatch(value):
        raise ValueError(f"path does not exist: {value}")

    url = _remote_url(value)

    if shutil.which("git") is None:
        raise ValueError("git is required to analyze remote repositories")

    tmp = Path(tempfile.mkdtemp(prefix="repomri-"))
    dest = tmp / "repo"
    cmd = ["git", "clone", "--quiet"]
    if depth is not None:
        cmd.extend(["--depth", str(depth)])
    cmd.extend(["--", url, str(dest)])

    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        proc = subprocess.run(
            cmd,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=120,
            check=False,
            env=env,
        )
    except subprocess.TimeoutExpired as exc:
        shutil.rmtree(tmp, ignore_errors=True)
        raise ValueError("repository clone timed out") from exc
    except OSError as exc:
        shutil.rmtree(tmp, ignore_errors=True)
        raise ValueError(f"could not start git: {exc}") from exc
    except KeyboardInterrupt:
        shutil.rmtree(tmp, ignore_errors=True)
        raise

    if proc.returncode != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        message = proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else "git clone failed"
        raise ValueError(message)

    return Source(root=dest, display_name=_remote_display_name(value), cleanup_dir=tmp)
