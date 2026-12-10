<div align="center">

<img src="https://img.shields.io/badge/VeritasNSE-Evidence.%20Debate.%20Discipline.-0F766E?style=for-the-badge" alt="VeritasNSE" />

# VeritasNSE
### Autonomous Multi-Agent Equity Research Desk & Risk-Controlled Paper Portfolio for Indian Retail Investors

[![React](https://img.shields.io/badge/Frontend-React%2018%20+%20TypeScript-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20(Python%203.12)-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![SQLite](https://img.shields.io/badge/Database-SQLite%20WAL%20+%20Audit%20Logs-0F766E?style=flat-square&logo=sqlite&logoColor=white)](https://sqlite.org)
[![Vite](https://img.shields.io/badge/Build%20Tool-Vite%205-646CFF?style=flat-square&logo=vite&logoColor=white)](https://vitejs.dev)
[![Accessibility](https://img.shields.io/badge/A11y-WCAG%202.2%20AA%20+%2010%20Languages-15803D?style=flat-square)](#accessibility--regional-languages)
[![Tests](https://img.shields.io/badge/Tests-19%20Pytest%20+%20Playwright%2FAxe-0F766E?style=flat-square)](#testing)

**Find the signal. Ignore the noise.**  
10-Role Multi-Agent Debate · Passage-Level Citations · Prompt-Injection & Rumour Shield · Calibrated Probabilistic Forecasts · Live Market Shock Lab · Virtual INR Paper Portfolio

</div>

---

## Chosen Vertical & The Problem

**Chosen Vertical:** Indian Retail Investment Research & Paper Portfolio Desk (**PROMPTWAVES 2026 by jsmyn.labs**).

Millions of first-time retail investors in India make decisions based on Telegram tips, social-media hype, and unverified headlines, while institutional desks run structured multi-analyst research. Generic AI tools often hallucinate numbers, lack primary-source citations, make vague uncalibrated calls, and are easily hijacked by planted rumours or prompt-injection payloads.

**VeritasNSE** solves this by uniting live NSE market data, hybrid evidence retrieval, a 10-role adversarial multi-agent debate, deterministic financial & risk math, and a live **Market Shock** verification lab into an accessible research terminal.

---

## Core Modules & Routes

| Module / Route | What it does |
|---|---|
| **Homepage & Live NSE Pulse** (`/`) | Asymmetric split hero with live NSE desk snapshot, 4-pillar capability strip, and real-time NSE watchlist cards with instant research modal |
| **Executive Research Dashboard** (`/dashboard`) | Live KPI summary, NSE company search, P/E & price overview, and one-click research launch |
| **Company Research Desk** (`/research`) | 60-day OHLCV price trend SVG chart, horizon selector (`7d` / `30d` / `90d`), probabilistic forecast, and 10-language + voice summary |
| **Multi-Agent Debate** (`/debate`) | Inspects all specialist & debate agents (`FundamentalAnalyst`, `TechnicalAnalyst`, `NewsSentimentAnalyst`, `MacroAnalyst`, `BullishAgent`, `BearishAgent`, `SkepticalAgent`, `ResearchJudge`, `RiskManager`, orchestrated by `Orchestrator`) |
| **Evidence Explorer** (`/evidence`) | Hybrid BM25 + TF-IDF RRF ranked passages with `passage_id`, freshness hours, contradiction alerts, and `QUARANTINED_POISONED` / `SUSPICIOUS` security flags |
| **Forecasts & Calibration** (`/forecasts`) | Probabilistic forecast (`UP` / `DOWN` / `NEUTRAL` / `ABSTAIN`) vs `NIFTY50`, assumptions, invalidation conditions, and out-of-sample Brier score & log loss |
| **Paper Portfolio** (`/portfolio`) | Virtual INR (`₹`) paper portfolio (`BUY` / `SELL`), realised & unrealised P&L, and transaction history (strictly paper trading only) |
| **Risk Analytics** (`/risk`) | HHI concentration, single-stock (`25%`) & sector (`45%`) limit breach detection, annualized volatility, max drawdown, and deterministic NIFTY/RBI stress tests |
| **Live Market Shock Lab** (`/shock`) | Inject `REAL_SHOCK` (RBI rate hike), `FAKE_SHOCK` (unverified fraud rumour), or `POISONED_DOCUMENT` (prompt injection), rerun analysis, and compare before/after forecasts |
| **Research History & Sources** (`/history`, `/sources`) | Persistent run history and live health/freshness status across all data & LLM adapters |

---

## Approach & How the Solution Works

1. **Evidence First & Manipulation Defense**:
   - External filings, news, and Market Shock inputs pass through `inspect_document()` (`backend/app/security/sanitizer.py`) to quarantine prompt-injection overrides (`QUARANTINED_POISONED`) and flag unverified hype/rumours (`SUSPICIOUS`) before any agent reads them.
   - `retrieve_and_verify_evidence()` (`backend/app/retrieval/hybrid.py`) ranks passages using BM25 + TF-IDF Cosine fused via Reciprocal Rank Fusion (RRF), tracks freshness, and flags contradictions.
2. **Parallel Multi-Agent Debate**:
   - `ResearchOrchestrator` (`backend/app/agents/orchestrator.py`) fans out 4 specialist analysts concurrently (`asyncio.gather`), runs `BullishAgent`, `BearishAgent`, and `SkepticalAgent`, then synthesizes via `ResearchJudge` (with automatic abstention if trusted evidence is insufficient) and gates sizing via `RiskManager`.
3. **Deterministic Financial & Risk Math**:
   - Technical indicators (RSI-14, SMA-20/50, annualized volatility, max drawdown), Brier score, log loss, HHI concentration, and stress tests are computed deterministically in Python—never hallucinated by an LLM.
4. **Dual Mode (Live Data + Deterministic Evaluation Mode)**:
   - **Live Mode (`EVAL_MODE=false`)**: Fetches real-time `.NS` NSE quotes via Yahoo Finance (`query1`/`query2.finance.yahoo.com`) and live Indian headlines via Google News RSS, with optional Groq (`llama-3.3-70b-versatile`) or Gemini (`gemini-2.0-flash`) narrative enrichment.
   - **Deterministic Eval Mode (`EVAL_MODE=true`)**: Runs the full multi-agent pipeline deterministically over clearly labeled `SIMULATION_FIXTURE` datasets for automated testing and offline verification.

---

## Tech Stack

- **Frontend**: React 18, TypeScript, Vite 5 (plus pure-WASM `esbuild-wasm` build fallback), custom WCAG 2.2 AA CSS design system
- **Backend**: Python 3.12, FastAPI, Pydantic v2, HTTPX, NumPy, Uvicorn
- **Persistence & Security**: SQLite (WAL mode, indexed tables: `research_runs`, `portfolios`, `holdings`, `transactions`, `market_shocks`, `audit_logs`), `X-API-Key` auth, sliding-window rate limiter, upload validation
- **Testing & Quality**: Pytest (12 tests), Ruff, Mypy, Playwright + `@axe-core/playwright`, Promptfoo config

---

## Accessibility & Regional Languages

- **WCAG 2.2 AA Controls**: Header **Accessibility** drawer (`#a11y-panel`) with **High Contrast Mode**, **Reduced Motion** (plus `prefers-reduced-motion`), **Wide Spacing**, and **Text Size** (`16px` / `18px` / `20px`), skip-to-content link, semantic landmarks, and keyboard navigation.
- **10 Indian Languages + Voice Read-Aloud**: Plain-language forecast summaries & Web Speech API (`speechSynthesis`) support in **English (`en-IN`)**, **हिन्दी (`hi-IN`)**, **தமிழ் (`ta-IN`)**, **తెలుగు (`te-IN`)**, **ಕನ್ನಡ (`kn-IN`)**, **മലയാളം (`ml-IN`)**, **मराठी (`mr-IN`)**, **বাংলা (`bn-IN`)**, **ગુજરાતી (`gu-IN`)**, and **ਪੰਜਾਬੀ (`pa-IN`)**.

---

## Running Locally

### 1. Clone & Configure Environment
```powershell
git clone https://github.com/immanuel-thomas-j/VeritasNSE.git
cd VeritasNSE
copy .env.example .env
```
*(Optional: set `EVAL_MODE=false` and add `GROQ_API_KEY` or `GEMINI_API_KEY` in `.env` for live LLM reasoning; live NSE quotes work without any API key.)*

### 2. Install & Run Backend (FastAPI)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

### 3. Build Frontend (Served Automatically at `/`)
```powershell
cd frontend
npm install
npm run build
# If native Rollup binaries are restricted on Windows, use: node build-wasm.mjs
```
Open **http://127.0.0.1:8000** (UI) or **http://127.0.0.1:8000/docs** (OpenAPI / Swagger).

---

## Testing

```powershell
# Backend unit, API, financial, efficiency, accessibility, and adversarial security tests (19 passed)
.\.venv\Scripts\python.exe -m pytest backend\tests -v

# Linting
.\.venv\Scripts\python.exe -m ruff check backend\app backend\tests

# Frontend TypeScript check & Playwright + axe-core E2E (with server running on :8000)
cd frontend
npx tsc --noEmit
npx playwright test
```

---

## Documentation
- [docs/AI_EVALUATOR_READINESS.md](docs/AI_EVALUATOR_READINESS.md) — 6-parameter matrix, test results, latency, security & accessibility findings
- [docs/HACKATHON_COMPLIANCE.md](docs/HACKATHON_COMPLIANCE.md) — 8-requirement + Market Shock compliance matrix
- [docs/FEATURE_MATRIX.md](docs/FEATURE_MATRIX.md) & [docs/feature-manifest.json](docs/feature-manifest.json) — Feature-to-code/API/test mapping
- [docs/API_REFERENCE.md](docs/API_REFERENCE.md) — Complete REST API inventory
- [SECURITY.md](SECURITY.md) & [docs/SECURITY.md](docs/SECURITY.md) & [docs/TESTING.md](docs/TESTING.md) — Security policy, architecture & test guide
- [docs/ACCESSIBILITY.md](docs/ACCESSIBILITY.md) — WCAG 2.2 AA & 10-language accessibility statement
- [docs/REPOSITORY_RESEARCH.md](docs/REPOSITORY_RESEARCH.md), [docs/COMPETITIVE_GAP_ANALYSIS.md](docs/COMPETITIVE_GAP_ANALYSIS.md), [docs/ARCHITECTURE_DECISIONS.md](docs/ARCHITECTURE_DECISIONS.md)

---

## Data Sources, Assumptions & AI Assistant Disclosure

- **Data Sources**:
  - **Yahoo Finance (`.NS` NSE tickers)**: Live/delayed OHLCV & equity quotes (`RELIANCE.NS`, `TCS.NS`, `HDFCBANK.NS`, `INFY.NS`, `ICICIBANK.NS`).
  - **Google News India RSS**: Live Indian market headlines (`news.google.com/rss`), sanitized before agent ingestion.
  - **NSE/BSE & RBI Reference Fixtures**: Structured filings and RBI MPC context in `backend/app/fixtures/indian_market.py` (tagged `SIMULATION_FIXTURE` in `EVAL_MODE=true` or fallback).
- **Assumptions & Guardrails**:
  - **Paper Trading Only**: All portfolio orders, cash, and P&L are simulated in virtual INR (`₹`). No real brokerage execution or SEBI-registered investment advice is provided.
  - Regional language summaries use deterministic structured templates paired with browser `speechSynthesis`.
- **AI Coding Assistant Disclosure**:
  - Developed with assistance from **Antigravity** (AI coding assistant). All code, builds, endpoints, and tests were executed and verified in this workspace.
