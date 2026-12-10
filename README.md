# ArthaDesk AI — Autonomous AI Research Desk for Indian Retail Investors

> **PROMPTWAVES 2026 by jsmyn.labs** — Built for verifiable functionality, security, deterministic evaluation, and WCAG 2.2 AA accessibility.

## 1. Exact Problem Statement
Build an autonomous AI research desk for Indian retail investors that:
1. Researches companies using filings, prices, news, and sentiment.
2. Uses at least three agents with different viewpoints to debate.
3. Commits to forecasts with explicit probabilities and time horizons.
4. Cites every factual claim with its original document and supporting passage.
5. Rejects rumours, coordinated hype, fake news, and malicious instructions.
6. Manages a risk-controlled paper portfolio.
7. Explains findings in simple language.
8. Maintains educational guardrails, risk disclosures, and paper-trading-only functionality.
9. Supports live **Market Shock** injection to introduce new information and rerun analysis.

## 2. Architecture & Technology Stack
- **Backend**: Python 3.12, FastAPI, Pydantic v2, SQLite (WAL mode, indexed tables), NumPy, `yfinance`, `httpx`.
- **Multi-Agent System**: 10-role async DAG orchestrator (`Orchestrator`, `FundamentalAnalyst`, `TechnicalAnalyst`, `NewsSentimentAnalyst`, `MacroAnalyst`, `BullishAgent`, `BearishAgent`, `SkepticalAgent`, `ResearchJudge`, `RiskManager`) with parallel analyst fan-out.
- **Evidence & Retrieval**: Hybrid BM25 + TF-IDF Cosine + Reciprocal Rank Fusion (RRF), passage-level citations, contradiction detection, and freshness tracking.
- **Security**: Prompt-injection & hype scanner, untrusted-data delimiter isolation, tool allowlists, API-key auth, rate limiting, upload validation, and immutable `audit_logs`.
- **Frontend**: React 18 + TypeScript + Vite (10 functional screens, WCAG 2.2 AA).
- **Testing & CI**: `pytest`, `ruff`, `mypy`, `pip-audit`, Playwright + `@axe-core/playwright`, and `promptfoo` config.

## 3. Quickstart (Reproducible Local Execution)

### Backend Setup & Run
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Frontend Build (Served Automatically by FastAPI at `/`)
```powershell
cd frontend
npm ci
npm run build
```
Then open `http://127.0.0.1:8000` (or `http://127.0.0.1:8000/docs` for interactive OpenAPI).

### Deterministic Evaluation Mode
By default, `EVAL_MODE=true` is enabled. It runs the **real** Python multi-agent pipeline, hybrid retriever, security sanitizer, forecasting math, and portfolio risk engine over clearly labeled `SIMULATION_FIXTURE` datasets for 6 NSE equities (`RELIANCE.NS`, `TCS.NS`, `HDFCBANK.NS`, `INFY.NS`, `ICICIBANK.NS`, `TATAMOTORS.NS`). Setting `EVAL_MODE=false` and `GEMINI_API_KEY=<key>` enables live `yfinance` and Gemini API calls with automatic fallback.

## 4. Environment Variables (`.env.example`)
| Variable | Default | Description |
|---|---|---|
| `EVAL_MODE` | `true` | `true` for deterministic fixtures; `false` for live `yfinance`/Gemini |
| `DATABASE_PATH` | `./data/arthadesk.db` | SQLite database file path |
| `API_AUTH_KEY` | `arthadesk-eval-key-2026` | API key (`X-API-Key` or Bearer) for protected endpoints |
| `GEMINI_API_KEY` | `""` | Optional Gemini API key for live LLM reasoning |
| `AGENT_TIMEOUT_SECONDS` | `12.0` | Per-agent timeout guardrail |
| `MAX_TOKEN_BUDGET_PER_RUN` | `16000` | Token budget per research run |
| `RATE_LIMIT_PER_MINUTE` | `120` | Sliding-window per-IP rate limit |

## 5. Testing Commands
```powershell
# Backend unit, integration, financial, and adversarial security tests
.\.venv\Scripts\python.exe -m pytest backend\tests -v

# Linting & Type Checking
.\.venv\Scripts\python.exe -m ruff check backend\app backend\tests
.\.venv\Scripts\python.exe -m mypy backend\app

# Playwright E2E + axe-core WCAG 2.2 AA (with backend running on :8000)
cd frontend; npx playwright test
```

## 6. Documentation Index
- [Feature Matrix](docs/FEATURE_MATRIX.md)
- [Machine-Readable Manifest](docs/feature-manifest.json)
- [API Reference](docs/API_REFERENCE.md)
- [Testing Guide](docs/TESTING.md)
- [Security Architecture](docs/SECURITY.md)
- [Hackathon Compliance](docs/HACKATHON_COMPLIANCE.md)
- [AI Evaluator Readiness Report](docs/AI_EVALUATOR_READINESS.md)
- [Repository Research](docs/REPOSITORY_RESEARCH.md)
- [Competitive Gap Analysis](docs/COMPETITIVE_GAP_ANALYSIS.md)
- [Architecture Decisions](docs/ARCHITECTURE_DECISIONS.md)

## 7. Data Sources, Models & AI Coding Assistant Disclosure (Handbook Section 4.1)
- **Market Data Sources**:
  - **Yahoo Finance (`.NS` NSE tickers)**: Live/delayed OHLCV & equity quotes via `query1.finance.yahoo.com` / `yfinance` (for educational research use; tickers like `RELIANCE.NS`, `TCS.NS`, `HDFCBANK.NS`, `INFY.NS`, `ICICIBANK.NS`).
  - **Google News India RSS**: Live Indian financial news headlines (`news.google.com/rss`), sanitized and verified through `backend/app/security/sanitizer.py`.
  - **NSE/BSE Corporate Filings & RBI Macro Reference**: Structured filings and RBI MPC statements in `backend/app/fixtures/indian_market.py` (clearly labeled `SIMULATION_FIXTURE` in deterministic evaluation mode or fallback).
- **Models & Stack**:
  - **Backend**: Python 3.12, FastAPI, Pydantic v2, SQLite (WAL), BM25 + TF-IDF RRF retrieval, deterministic 10-role multi-agent engine, optional Google Gemini (`gemini-2.0-flash`) when `GEMINI_API_KEY` is configured.
  - **Frontend**: React 18, TypeScript, Vite, WCAG 2.2 AA accessible UI with Web Speech API voice read-aloud and English/Hindi summary toggle.
- **AI Coding Assistant Disclosure**:
  - Built with assistance from **Antigravity** (AI coding assistant). All generated code, tests, and endpoints were executed and verified in this workspace.

## 8. Submission Overview (Vertical, Approach, Workflow & Assumptions)
- **Chosen Vertical**: **Indian Retail Investment Research & Paper Portfolio Desk** (PROMPTWAVES 2026 — Financial Research for Indian Retail Investors).
- **Approach and Logic**:
  1. **Evidence First**: Ingest filings, OHLCV prices, live news, and macro policy; sanitize all external text with prompt-injection and rumour/hype scanners; rank via hybrid BM25 + TF-IDF RRF retrieval.
  2. **Adversarial Multi-Agent Debate**: Run 4 specialist analysts in parallel (`FundamentalAnalyst`, `TechnicalAnalyst`, `NewsSentimentAnalyst`, `MacroAnalyst`), followed by `BullishAgent`, `BearishAgent`, and `SkepticalAgent` to challenge weak citations and contradictions.
  3. **Calibrated Commitment & Risk Gate**: `ResearchJudge` outputs an explicit direction, probability, horizon (`7d`/`30d`/`90d`), benchmark (`NIFTY50`), invalidation conditions, and abstains if trusted evidence is insufficient; `RiskManager` enforces volatility-scaled position caps.
  4. **Deterministic Financial & Portfolio Engine**: All technical indicators (RSI, SMA, volatility, drawdown), Brier/log-loss calibration, and virtual INR paper portfolio metrics are computed deterministically without LLM math.
- **How the Solution Works**:
  - FastAPI serves the REST API (`/api/v1/*`), OpenAPI docs (`/docs`), and the built React + TypeScript terminal (`/`) from a single process backed by SQLite (WAL mode).
  - Live mode fetches real-time NSE quotes (`query1`/`query2.finance.yahoo.com`) and live Indian news RSS (`news.google.com/rss`), with optional Groq (`llama-3.3-70b-versatile`) or Gemini reasoning.
  - Evaluators can test every workflow deterministically in `EVAL_MODE=true` and inject live `REAL_SHOCK`, `FAKE_SHOCK`, or `POISONED_DOCUMENT` events at `/shock`.
- **Assumptions Made**:
  - All trades are **virtual INR paper trades only**; no real brokerage orders or SEBI-registered advice are provided.
  - In `EVAL_MODE=true` or when external feeds are unreachable, clearly labeled `SIMULATION_FIXTURE` datasets provide deterministic fallback so evaluation never breaks.
  - Regional language summaries (`hi`, `ta`, `te`, `kn`, `ml`, `mr`, `bn`, `gu`, `pa`) use deterministic structured templates paired with browser Web Speech API (`speechSynthesis`) for voice read-aloud.
