# Architecture Decisions (ADRs)

## ADR-001: FastAPI + Pydantic v2 + SQLite (WAL) / PostgreSQL-ready Backend
- **Context**: The system needs strict schema validation, OpenAPI discoverability, async parallel agent execution, and zero-config reproducible startup for both local evaluation and Cloud Run.
- **Decision**: Use Python 3.12 with FastAPI, Pydantic v2, and SQLite (with `WAL` mode and indexed tables) behind a clean repository layer (`backend/app/db/`), configurable via `DATABASE_URL`.
- **Consequences**: Evaluators can start the app with a single command and zero external DB setup, while production deployments can mount persistent storage or swap to managed PostgreSQL.

## ADR-002: Typed Async DAG Multi-Agent Orchestrator
- **Context**: 10 distinct agent roles must run with parallel analyst fan-out, structured debate (Bull, Bear, Skeptic), Judge synthesis, and Risk Manager gating, plus full execution logs and token budgets.
- **Decision**: Implement a typed async DAG orchestrator (`backend/app/agents/orchestrator.py`) inspired by LangGraph's state-graph model. Independent analysts (`Fundamental`, `Technical`, `NewsSentiment`, `Macro`) execute concurrently via `asyncio.gather` with per-agent timeouts and bounded retries.
- **Consequences**: Measurable latency reduction via parallelism, deterministic execution in `EVAL_MODE=true`, and optional live Gemini API calls when `GEMINI_API_KEY` is configured.

## ADR-003: Hybrid Retrieval (BM25 + TF-IDF Cosine + RRF) with Strict Citation Enforcement
- **Context**: Every factual claim must cite an original document and supporting passage, detect contradictions, and track freshness without heavy vector-DB container bloat.
- **Decision**: Implement an in-process hybrid retriever (`backend/app/retrieval/hybrid.py`) combining BM25 lexical scoring and character/word n-gram TF-IDF cosine similarity fused via Reciprocal Rank Fusion (RRF), plus passage-level contradiction and freshness checks.
- **Consequences**: Fast (<10 ms), deterministic, zero external vector-DB dependency, and 100% auditable passage IDs.

## ADR-004: Defense-in-Depth Against Prompt Injection & Market Manipulation
- **Context**: External news, filings, and Market Shock inputs are untrusted and may contain direct/indirect prompt injections, fake fraud allegations, or coordinated hype.
- **Decision**: Treat all retrieved text as untrusted data wrapped in structural delimiters; run a multi-pattern injection & manipulation scanner (`backend/app/security/sanitizer.py`) prior to agent consumption; enforce per-agent tool allowlists; validate all outputs against Pydantic schemas; and record every security event in `audit_logs`.
- **Consequences**: Poisoned documents are quarantined before they can hijack agent verdicts, and fake/unverified shocks are flagged rather than blindly acted upon.

## ADR-005: Deterministic Financial & Risk Engine (No LLM Math)
- **Context**: LLMs must never hallucinate portfolio valuations, P&L, volatility, drawdown, or Brier scores.
- **Decision**: All financial metrics, technical indicators (RSI, SMA), portfolio risk limits, stress tests, and forecast calibration scores (Brier score, log loss) are computed deterministically in `backend/app/portfolio/` and `backend/app/forecasting/`.
- **Consequences**: 100% reproducible, unit-tested financial calculations.

## ADR-006: React + Vite + TypeScript Accessible Research Terminal
- **Context**: Evaluators and retail investors need 10 functional screens meeting WCAG 2.2 AA standards.
- **Decision**: Build a React 18 + TypeScript + Vite frontend (`frontend/`) with semantic HTML5 landmarks, keyboard-navigable tabs/tables, high-contrast dark/light-safe palette, accessible SVG charts with data tables/ARIA labels, and automated Playwright + `axe-core` verification.
