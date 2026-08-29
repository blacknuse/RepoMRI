# RepoMRI

**See what a repository is made of before you spend an afternoon reading it.**

RepoMRI is a small CLI with no third-party runtime dependencies. It scans a codebase and builds a practical diagnostic snapshot: source inventory, local dependency edges, circular imports, Git hot spots, conventional entrypoints, and files that may be disconnected from the rest of the project.

It works on a local directory, a Git URL, or a GitHub-style `owner/repository` name.

```text
$ repomri pallets/flask --depth 200

REPOSITORY MRI flask
────────────────────────────────────────────────────────────────────
Modules         34               Lines             10,842
Source size     418.7 KB         Entrypoints       2
Cycles          0                Dead candidates   3
Commits         200              Contributors      29

LANGUAGES
  Python         ██████████████████    10,842 lines

HOT FILES
   1. src/flask/app.py                              91 changes · 12 in · 7 out
   2. src/flask/cli.py                              53 changes ·  8 in · 6 out
```

## Why

Large repositories rarely have one problem. They have a shape: a few files everything touches, modules nobody remembers, cycles that appeared gradually, and directories that look important but barely participate in the current architecture.

RepoMRI tries to expose that shape quickly. It is deliberately conservative about its claims. A file with no incoming static import is a **dead-module candidate**, not proven dead code. A hot file is a place worth inspecting, not automatically a bad file.

## Install

Requires Python 3.10+. Git is only required for remote repositories and Git-history metrics.

From the repository root:

```bash
python -m pip install -e .
```

Then:

```bash
repomri .
repomri https://github.com/pallets/flask.git --depth 200
repomri pallets/flask --html report.html --open
repomri . --json report.repomri.json
```

### Run from a checkout without installing

For a quick local run, use the small source-tree launcher:

```bash
python run.py .
```

On Windows you can use either of these:

```powershell
py run.py .
.\run.cmd .
```

Direct execution of the package entry point is also supported for development checkouts. For example, this works from `src\repomri` on Windows:

```powershell
py __main__.py
```

The normal installed entry points remain `repomri ...` and `python -m repomri ...`.

## What it currently checks

- Source files across Python, JavaScript/TypeScript, Rust, Go, Java, Kotlin, C/C++, C#, Ruby, PHP, Swift, Lua, shell, SQL, Vue and Svelte.
- Local dependency edges for Python, JS/TS-family projects, and a small subset of Rust module syntax.
- Strongly connected components in the local import graph (reported as circular dependency groups).
- Conventional entrypoints such as `main.py`, `app.py`, `server.ts`, `main.rs`, and files under `bin/`.
- Git commit counts, contributor counts, per-file change frequency, most recent touch date, and per-file contributor count.
- Hot-file ranking using dependency centrality, Git activity, source size, and a few maintainability signals.
- Dead-module candidates: supported source files with no detected incoming local dependency, excluding common test/script/config patterns.
- A standalone HTML report with a dependency map and source inventory.

## HTML report

```bash
repomri . --html repomri-report.html --open
```

The report is a single file. There is no web server and no JavaScript framework to install. The dependency map is rendered as inline SVG, so it can be attached to an issue or opened later without RepoMRI running.

## How the scoring works

RepoMRI intentionally keeps the first version explainable.

A hot-file score combines:

1. incoming dependency edges (highest structural weight),
2. outgoing dependency edges,
3. relative Git change frequency,
4. relative file size,
5. a small weight for simple maintainability signals.

The scoring is there to order a reading list. It should not be treated as a quality grade.

## Known limits

Static import resolution is messy in real projects. Path aliases, generated source, framework loaders, reflection, plugin registries, monorepo package maps, build-system rewrites, and runtime imports can all hide edges from RepoMRI. Git rename history is also not followed across old filenames yet.

That is why the current CLI says **candidate** where it cannot prove something.

The next useful layer is runtime tracing: observing which modules and call paths actually participate in a test run or application session. See [ROADMAP.md](ROADMAP.md).

## Contributing

Bug reports with a small public reproduction repository are especially useful. If RepoMRI misses a local dependency edge, include the language, import statement, and expected target file.

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and pull request notes. Release changes are tracked in [CHANGELOG.md](CHANGELOG.md).

## License

MIT
