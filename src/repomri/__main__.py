"""Package entry point for ``python -m repomri`` and direct source execution."""

from __future__ import annotations

import sys
from pathlib import Path


# ``python src/repomri/__main__.py`` does not give this file a package context.
# Supporting that form is useful while hacking on a checkout, so add ``src`` to
# sys.path and import through the real package name. Installed/module execution
# keeps the normal relative import path.
if __package__ in {None, ""}:
    src_dir = Path(__file__).resolve().parents[1]
    if str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))
    from repomri.cli import main
else:
    from .cli import main


if __name__ == "__main__":
    raise SystemExit(main())
