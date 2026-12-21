# 0003. Initial technology choices
- Status: proposed
- Date: 2026-12-22

## Context
From the first probationary report: initial hypotheses, not yet measured.
## Options considered
Runtime: llama.cpp / Ollama / vLLM. Storage: PostgreSQL+pgvector / +Qdrant / +Chroma. Retrieval: BM25 / dense / BM25+dense (RRF).
## Decision (proposed)
llama.cpp, PostgreSQL + pgvector, hybrid BM25+dense with a separate local BM25 component, FastAPI.
## Consequences
Must be validated by benchmarks (model, memory, latency, retrieval metrics) before status becomes accepted.
