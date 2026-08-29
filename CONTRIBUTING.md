# Contributing

Thanks for taking a look at RepoMRI.

The project has one rule for analyzers: prefer a smaller finding we can explain over a broad finding that produces noisy output.

## Local setup

```bash
git clone <your fork>
cd repomri
python -m venv .venv
# activate .venv
python -m pip install -e '.[dev]'
pytest
ruff check src tests
```

## Good bug reports

Import-resolution bugs are easiest to fix when the issue contains:

- the smallest repository or file layout that reproduces the miss,
- the import statement,
- the source file RepoMRI reports it from,
- the local target file you expected it to resolve to.

Please avoid attaching private repositories to public issues.

## Pull requests

Keep parser changes covered by a fixture or a temporary-repository test. Avoid adding a runtime dependency for something that can be implemented clearly with the standard library.

If a heuristic can produce false positives, name it as a candidate or signal in both code and user-facing text.
