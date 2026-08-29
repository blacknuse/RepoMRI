# Changelog

## 0.2.1

Small Windows/source-checkout reliability release.

- allow `py __main__.py` / `python src/repomri/__main__.py` without a package-context import failure
- add `run.py` and `run.cmd` for running a checkout without installing it
- preserve the actual repository name for remote Git/GitHub sources instead of reporting the temporary clone directory as `repo`
- scope Git history to the directory being scanned, so subdirectory scans attach churn to the correct relative paths
- decode Git output as UTF-8 with replacement rather than depending on the host console code page
- fall back to ASCII bars/separators on terminals whose output encoding cannot represent the Unicode report glyphs
- disable interactive Git credential prompts during remote clone attempts so inaccessible remotes fail instead of hanging for input
- add subprocess smoke tests for the direct package entry point and source-tree launcher

## 0.2.0

This release is mostly a reliability pass over the first scanner.

- replaced recursive/fragile cycle traversal with an iterative SCC implementation suitable for large graphs
- fixed embedded report data so the HTML `<script type="application/json">` payload is valid JSON and cannot be terminated by repository-controlled text
- fixed physical line counts for files ending in a newline
- report Python syntax parse failures instead of silently treating the file as import-free
- preserve Unicode Git paths when attaching history to scanned files
- reject zero and negative shallow-clone depths
- recognize JavaScript/TypeScript `export ... from` edges
- handle missing Git and Git command failures without leaking low-level exceptions during local scans
- expanded regression coverage for CLI output, HTML/JSON export, source resolution, large graphs, relative imports, re-exports, and Unicode Git history

## 0.1.0

Initial static scanner with source inventory, local dependency graphs, Git activity, heuristic entrypoints, dead-module candidates, JSON export, and standalone HTML reports.
