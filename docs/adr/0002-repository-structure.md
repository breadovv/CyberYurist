# 0002. Repository structure
- Status: accepted
- Date: 2026-12-22

## Decision
Single monorepo with `backend`, `frontend`, `corpus`, `ml`, `eval`, `deploy`, `docs`, `thesis`. Public/synthetic data only; model weights and raw corpus data are git-ignored.
## Consequences
Simple solo workflow; one CI pipeline; generated data must be reproducible by scripts.
