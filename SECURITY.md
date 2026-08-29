# Security

RepoMRI reads repository files and invokes local `git` commands. It does not execute code from the repository being analyzed.

Do not report ordinary false positives as security issues. For a vulnerability in RepoMRI itself, please open a private security advisory on GitHub once the repository is published.

When analyzing an untrusted repository, avoid manually running its build scripts, package-manager hooks, or test suite unless you have isolated the environment yourself.
