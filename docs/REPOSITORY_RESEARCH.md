# Repository Research — PROMPTWAVES 2026

This document summarizes our inspection of the 14 reference repositories specified in the PROMPTWAVES 2026 engineering brief. Each repository was inspected for architecture, source modules, dependencies, licensing, security posture, testing approach, and reusable patterns.

## 1. Multi-Agent & Orchestration Repositories

### 1.1 `TauricResearch/TradingAgents`
- **License**: Apache-2.0 | **Language**: TypeScript | **Stars**: ~126k
- **Observed Root & Source Modules**: `src/agents`, `src/cli`, `src/compute`, `src/config`, `src/contracts`, `src/data`, `src/engine`, `src/headless`, `src/models`, `src/store`, `src/tools`.
- **Architecture & Patterns**: Clean separation between `contracts` (typed interfaces), `agents` (role-specific analysts/traders/risk), `engine` (execution loop), `headless` (programmatic runner), and `store` (state persistence). Uses `biome.json` for fast linting/formatting.
- **Missing for PromptWaves**: Primarily US-centric trading workflows; lacks Indian NSE/SEBI filing ingestion, passage-level citation enforcement, WCAG 2.2 AA web terminal, and adversarial Market Shock injection.

### 1.2 `Ruixing0328/multi-agent-investment-research-system`
- **License**: MIT | **Language**: Python
- **Observed Modules**: `multi_agent_modular_investment_research_system/{config, docs, fixtures, multi_agent_modular_investment_research_system, tests}`, `pyproject.toml`, `.env.example`.
- **Architecture & Patterns**: Modular Python package with explicit `fixtures/` for deterministic testing and reproducible equity research.
- **Reusable Patterns**: Fixture-driven deterministic evaluation mode and modular agent separation.
- **Missing**: Live Market Shock comparison, paper portfolio risk engine, security/prompt-injection guardrails, and web UI.

### 1.3 `langchain-ai/langgraph`
- **License**: MIT | **Language**: Python | **Stars**: ~46k
- **Architecture & Patterns**: Stateful directed-graph (DAG/cyclic) orchestration with typed state schemas, checkpointing, and parallel node fan-out/fan-in.
- **Decision**: Adopt the typed state-graph and parallel fan-out/fan-in pattern directly in a lightweight, zero-overhead async Python orchestrator (`backend/app/agents/orchestrator.py`) so execution is deterministic, inspectable, and free of heavy runtime version conflicts.

## 2. Financial RAG & Evidence Retrieval Repositories

### 2.1 `RealSerendipity/FinRAG`
- **License**: MIT | **Language**: Python
- **Observed Modules**: `backend/{data, eval, experiments, prompts, sql, src, tests}`, `frontend/`, `infra/`.
- **Architecture & Patterns**: Full-stack separation (`backend`, `frontend`, `infra`) with SQL persistence and dedicated `eval/` and `prompts/` directories.
- **Missing**: Indian market (NSE/BSE/SEBI) support, multi-agent adversarial debate, and paper portfolio risk management.

### 2.2 `shubham8kale/financial-research-agent`
- **License**: MIT | **Language**: Python
- **Observed Modules**: `agent/{contract.py, figures.py, financial_agent.py, mcp_agent.py, memory.py, meter.py, observations.py, pricing.py}`, `api/`, `ingestion/`, `retrieval/`, `mcp_server/`, `eval/`, `tests/`, `web/`.
- **Reusable Patterns**: Token/cost metering (`meter.py`), structured agent contracts (`contract.py`), and separated `ingestion/` + `retrieval/` + `api/`.

### 2.3 `adwitiyashukla/sec-rag-platform`
- **License**: MIT | **Language**: Python
- **Observed Modules**: `src/secrag/`, `evals/`, `tests/`, `ui/`, `scripts/`, `pyproject.toml`.
- **Key Pattern**: Hybrid retrieval (dense + BM25) with Reciprocal Rank Fusion (RRF), deterministic computation of financial figures rather than LLM-generated math, and groundedness verification on every answer.
- **Adopted**: Deterministic financial math + hybrid BM25/TF-IDF RRF retrieval + strict passage-level citation verification.

### 2.4 `paragkane/rag-financial-insights`
- **License**: None specified | **Language**: Python
- **Observed Modules**: `backend/{app.py, src, tests, scripts}`, `charts/`, `frontend/`, `shared/`, `workers/`.
- **Key Pattern**: Separation of `shared/` schemas and `workers/` for async processing.

## 3. Indian Market Data MCP Repositories

### 3.1 `kcodweb/india-market-mcp`
- **License**: MIT | **Language**: Python (`pyproject.toml`, `uv.lock`, `src/`, `tests/`)
- **Capabilities**: NSE quotes, indices, option-chain analytics, company financials, shareholding, corporate actions, and mutual funds without paid API keys.
- **Risk**: Direct NSE scraping endpoints can rate-limit or block cloud IPs; therefore, our adapter layer wraps `yfinance` + NSE public interfaces with caching, bounded retries, freshness metadata, and deterministic fallback fixtures.

### 3.2 `icharshal/NSE-MCP`
- **License**: Apache-2.0 | **Language**: TypeScript (`src/`, `package.json`, `tsconfig.json`)
- **Capabilities**: NSE/BSE stock market data tools over MCP.
- **Takeaway**: Confirms the need for a clean provider adapter interface that distinguishes `LIVE`, `DELAYED`, `HISTORICAL`, and `SIMULATION_FIXTURE` data states.

## 4. Testing, Evaluation, Accessibility & Quantitative Libraries

### 4.1 `promptfoo/promptfoo`
- **License**: MIT | **Language**: TypeScript | **Stars**: ~28k
- **Role**: Declarative LLM/agent red-teaming and prompt-injection evaluation. We include a `promptfoo` configuration (`tests/security/promptfooconfig.yaml`) alongside executable Python adversarial tests (`tests/test_security_adversarial.py`) so security checks run both in CI (`pytest`) and via Promptfoo CLI.

### 4.2 `pytest-dev/pytest`
- **License**: MIT | **Language**: Python | **Stars**: ~15k
- **Role**: Primary backend unit, integration, API, financial math, security, and regression test runner.

### 4.3 `microsoft/playwright`
- **License**: Apache-2.0 | **Language**: TypeScript | **Stars**: ~102k
- **Role**: End-to-end browser testing across all user journeys (company search, research workflow, debate inspection, citations, portfolio, Market Shock).

### 4.4 `dequelabs/axe-core`
- **License**: MPL-2.0 | **Language**: JavaScript/HTML | **Stars**: ~8k
- **Role**: Automated WCAG 2.2 AA accessibility auditing integrated into Playwright E2E tests (`@axe-core/playwright`).

### 4.5 `polakowo/vectorbt`
- **License**: NOASSERTION (custom/Apache-derived) | **Language**: Python | **Stars**: ~10k
- **Role**: Quantitative portfolio/backtesting reference. Because `vectorbt` pulls heavy compiled dependencies (Numba/LLVM) that slow container builds, we implement deterministic, zero-bloat numpy/pure-Python financial & risk calculations (Sharpe, annualized volatility, max drawdown, Brier score, log loss, HHI concentration, stress tests) verified by dedicated unit tests.

## 5. Summary of License Compatibility
All adopted patterns and runtime dependencies use permissive open-source licenses (MIT, Apache-2.0, BSD, MPL-2.0). No GPL/AGPL dependencies are introduced.
