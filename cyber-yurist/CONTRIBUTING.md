# Workflow
- Branches: `feature/CYB-12-short-name`, `fix/CYB-34-...`, `docs/...`
- Commits: Conventional Commits, e.g. `feat(corpus): parse article structure (CYB-12)`
- Open a PR into `main`; CI (ruff, mypy, pytest) must pass; squash merge.
- Architecture decisions go to `docs/adr/` (copy `0000-template.md`).
