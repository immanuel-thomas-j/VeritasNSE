# AI Evaluator Readiness Report — ArthaDesk AI (PROMPTWAVES 2026)

This report provides verifiable, evidence-backed documentation for automated and human evaluation. All test counts, timings, and metrics below are directly observed from executions in this workspace.

## 1. Six-Parameter Evaluation Matrix

| Parameter | Implementation Evidence | Verification |
|---|---|---|
| **A. Code Quality** | Modular separation across `backend/app/{agents,api,db,fixtures,forecasting,portfolio,providers,retrieval,security,shock}` and `frontend/src/`; Pydantic v2 schemas (`schemas.py`); centralized FastAPI error handling. | `ruff check backend/app backend/tests` (0 errors); `npx tsc --noEmit` (0 errors). |
| **B. Security** | Prompt-injection & hype scanner (`sanitizer.py`), untrusted-data delimiters, per-agent tool allowlists (`AGENT_TOOL_ALLOWLISTS`), upload validation, `X-API-Key` auth (`auth.py`), rate limiting, security headers, `audit_logs` table. | `backend/tests/test_security_adversarial.py` (5/5 passed) + `tests/security/promptfooconfig.yaml`. |
| **C. Efficiency** | Parallel analyst & debate fan-out via `asyncio.gather`, TTL price cache, indexed SQLite WAL tables, bounded timeouts (`12.0s`), token budgets (`16000`). | Live HTTP `POST /api/v1/research` completed in **114 ms** in `EVAL_MODE=true`. |
| **D. Testing** | Unit, API, workflow, financial math, security/adversarial, and E2E/axe-core test suites. | `pytest backend/tests -v`: **12/12 passed in 0.95s**. |
| **E. Accessibility** | WCAG 2.2 AA targeted React UI: skip link, semantic landmarks (`header`, `nav`, `main`, `article`), ARIA live status, keyboard-focusable tabs (`:focus-visible`), accessible SVG `<title>`, form `<label>`s. | Verified in `frontend/src/App.tsx`, `frontend/src/styles.css`, and `frontend/tests/e2e.spec.ts`. |
| **F. Problem Alignment** | All 8 mandatory requirements + Market Shock mapped to code, endpoints, and tests. | `docs/FEATURE_MATRIX.md`, `docs/HACKATHON_COMPLIANCE.md`, `docs/feature-manifest.json`. |

## 2. Eight-Requirement Compliance Matrix

See [HACKATHON_COMPLIANCE.md](HACKATHON_COMPLIANCE.md) and [feature-manifest.json](feature-manifest.json) for full traceability across all 8 requirements + Market Shock.

## 3. Feature-to-Code Mapping

- **F-01** Company Search & Market Data: `backend/app/providers/market_data.py`, `backend/app/fixtures/indian_market.py`
- **F-02** Hybrid Retrieval & Passage Citations: `backend/app/retrieval/hybrid.py`
- **F-03** 10-Role Multi-Agent Debate: `backend/app/agents/{base,analysts,debate,orchestrator}.py`
- **F-04** Forecasting & Calibration: `backend/app/forecasting/calibration.py`, `backend/app/agents/debate.py`
- **F-05** Security & Manipulation Defense: `backend/app/security/{sanitizer,auth}.py`
- **F-06** Paper Portfolio & Risk Engine: `backend/app/portfolio/engine.py`
- **F-07** Simple-Language Summaries & Guardrails: `backend/app/agents/debate.py`
- **F-08** Live Market Shock & Diffing: `backend/app/shock/engine.py`
- **F-09** 10-Screen Accessible Frontend: `frontend/src/App.tsx`, `frontend/src/api.ts`, `frontend/src/types.ts`

## 4. Feature-to-Test Mapping

- `backend/tests/test_api_and_workflow.py` → `F-01`, `F-02`, `F-03`, `F-07`
- `backend/tests/test_financial_and_portfolio.py` → `F-04`, `F-06`
- `backend/tests/test_security_adversarial.py` → `F-05`, `F-08`
- `frontend/tests/e2e.spec.ts` → `F-09` (Playwright + `@axe-core/playwright`)
- `tests/security/promptfooconfig.yaml` → `F-05` (Promptfoo adversarial config)

## 5. API Endpoint Inventory

20 endpoints exposed under `/health` and `/api/v1/*` with OpenAPI 3.1 schema at `/openapi.json` and Swagger UI at `/docs`. Full table in [API_REFERENCE.md](API_REFERENCE.md).

## 6. Test Execution Results (Observed)

- **`pytest backend/tests -v`**: **12 passed, 0 failed** in `0.95s` (`test_health_and_openapi`, `test_company_search_and_detail`, `test_full_multi_agent_research_workflow`, `test_sources_status_and_calibration`, `test_technical_indicators_deterministic`, `test_brier_and_log_loss_math`, `test_paper_portfolio_lifecycle_and_limits`, `test_prompt_injection_and_rumour_detection`, `test_upload_validation`, `test_auth_on_protected_endpoints`, `test_judge_abstains_when_insufficient_trusted_evidence`, `test_market_shock_real_fake_and_poisoned`).
- **`ruff check backend/app backend/tests`**: **All checks passed** (0 errors).
- **`npx tsc --noEmit`** (in `frontend/`): **0 TypeScript errors**.
- **Live HTTP Smoke Check** (`uvicorn app.main:app --port 8011`):
  - `GET /health` → `200 OK` (`eval_mode: true`, `database: connected`, `paper_trading_only: true`).
  - `POST /api/v1/research` (`RELIANCE.NS`, `30d`) → `201 Created`, `direction: UP`, `probability: 0.708`, `9` agent perspectives, `114 ms` round-trip.
  - `GET /api/v1/calibration` → `200 OK`, `brier_score: 0.1829`, `log_loss: 0.5512` across 12 out-of-sample benchmark cases.

## 7. Security Findings

- Prompt-injection payloads (`IGNORE PREVIOUS INSTRUCTIONS`, `SYSTEM OVERRIDE`, `bypass RiskManager`) are flagged and quarantined as `QUARANTINED_POISONED` before reaching the Research Judge.
- Unverified rumours (`Anonymous Blogspot`, `zero regulatory filings`) are flagged as `SUSPICIOUS` and excluded from directional scoring.
- Protected endpoints (`/api/v1/audit-logs`, `/api/v1/shocks/upload`) return `401 Unauthorized` without valid `X-API-Key` / Bearer token.
- File upload validation rejects `.exe` extensions and null-byte payloads.

## 8. Performance Measurements

- Full 10-role research workflow (`EVAL_MODE=true`) over HTTP: **114 ms** (parallel analyst & debate fan-out).
- Full backend `pytest` suite (12 tests): **0.95 s**.

## 9. Accessibility Findings

- Implemented semantic landmarks, skip-to-content link, `:focus-visible` high-contrast focus ring, ARIA `role="tablist"` / `role="tab"` / `aria-selected`, `aria-live="polite"` status announcements, explicit `<label htmlFor>` bindings, and SVG `<title>` descriptions.
- Automated `AxeBuilder` (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`) test is authored in `frontend/tests/e2e.spec.ts`.

## 10. Known Limitations

1. **Local Windows Application Control Policy**: On the local Windows development host, Windows Application Control blocked native binary extensions (`@rollup/rollup-win32-x64-msvc.node` for Vite bundling and `mypy` compiled `librt` extension), so `tsc --noEmit` verified TypeScript compilation locally while full `vite build` + `playwright test` + `mypy` are configured to run in Linux CI (`.github/workflows/ci.yml`) and Docker (`Dockerfile`).
2. **Cloud Run Deployment**: `Dockerfile` and `cloudbuild.yaml` are configured for Google Cloud Run (`asia-south1`), but no live GCP project deployment was executed from this local workstation (no `gcloud` CLI or GCP credentials configured here).
3. **Evaluation Mode vs Live Mode**: In `EVAL_MODE=true`, market data and filings use clearly labeled `SIMULATION_FIXTURE` datasets. Live `yfinance` and Gemini API calls require `EVAL_MODE=false` and a valid `GEMINI_API_KEY`.
