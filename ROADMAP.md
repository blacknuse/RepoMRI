# Roadmap

RepoMRI starts with a static snapshot. The longer-term goal is to connect that snapshot to actual repository behavior without turning the tool into a heavyweight hosted service.

## 0.1 — Static baseline

- [x] source inventory
- [x] Python import graph
- [x] JS/TS relative import graph
- [x] basic Rust module edges
- [x] circular dependency groups
- [x] Git hot-file signals
- [x] dead-module candidates
- [x] standalone HTML report
- [x] JSON export

## 0.2 — Reliability pass

- [x] iterative cycle detection for large graphs
- [x] valid, script-safe embedded JSON in HTML reports
- [x] correct physical line counting
- [x] explicit syntax-parse failure signals for Python
- [x] Unicode-safe Git filename history
- [x] invalid shallow-clone depth validation
- [x] JS/TS `export ... from` dependency detection

## 0.3 — Better repository models

- [ ] `tsconfig.json` / `jsconfig.json` path aliases
- [ ] Python `src/` package-root inference and editable package metadata
- [ ] Go module-local import resolution
- [ ] Java/Kotlin package graph
- [ ] C/C++ include graph
- [ ] workspace / monorepo package boundaries
- [ ] `pyproject.toml`, `package.json`, Cargo, Go and Maven/Gradle entrypoint hints

## 0.4 — History archaeology

- [ ] co-change graph: files that repeatedly change together
- [ ] cycle-introducing commit lookup
- [ ] ownership concentration and bus-factor hints
- [ ] architectural drift between two refs
- [ ] churn-vs-complexity view

## 0.5 — Runtime MRI

- [ ] Python import/runtime trace adapter
- [ ] Node module/runtime trace adapter
- [ ] test-run coverage overlay
- [ ] static edge vs observed edge comparison
- [ ] reproducible trace bundles

## 1.0

A repository report should answer four questions well:

1. Where does execution probably begin?
2. Which parts of the repository hold the architecture together?
3. Where has maintenance pressure accumulated?
4. Which findings are static guesses, and which were observed at runtime?
