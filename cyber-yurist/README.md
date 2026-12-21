# CyberYurist (CyberЮрист)

Local AI assistant for finding legal provisions and reviewing documents for compliance with Kazakhstan's cybersecurity legislation. Diploma project, Astana IT University (Software Engineering).

**Author:** Alisher Bolatkhanov

> Status: early development. Nothing here is legal advice. Evaluation results will be published in `eval/` only after they are measured.

## Goals
- Find exact legal provisions with traceable citations and revision awareness (assessment date).
- Review internal policy documents; link findings to document passages and provisions.
- Keep the complete processing path (models, search, files, logs) inside the protected environment.

## Repository layout
| Path | Purpose |
|---|---|
| `backend/` | FastAPI application (auth, retrieval, answer service, document review) |
| `frontend/` | Web UI (local assets only, no external requests) |
| `corpus/` | Legal corpus tooling, schema, manifests (public texts only) |
| `ml/` | Model runtime config, embeddings, reranking, prompts |
| `eval/` | Evaluation scenarios, harness, results |
| `deploy/` | Docker Compose, network isolation, offline install |
| `docs/` | Scope, requirements, architecture, ADRs (`docs/adr/`) |
| `thesis/` | Diploma thesis sources |

## Quick start (development)
```bash
cp .env.example .env
make install        # backend dev dependencies
make test           # run backend tests
make run            # start API on http://localhost:8000
make up             # start PostgreSQL + pgvector (Docker)
```

## Rules
- No private or internal organisation documents in this repo. Use public or synthetic examples only.
- No secrets in git. Use `.env` (ignored).
- Work through branches and pull requests; reference YouTrack IDs (`CYB-n`) in commits.
- See [CONTRIBUTING.md](CONTRIBUTING.md).
