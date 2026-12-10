# Feature-to-Requirement Matrix

| Feature ID | Feature | Requirement | Implementation Module | API Endpoint | Test File |
|---|---|---|---|---|---|
| `F-01` | Company Search & NSE Market Data Adapter | Req 1 | `backend/app/providers/market_data.py` | `GET /api/v1/companies` | `backend/tests/test_api_and_workflow.py` |
| `F-02` | Hybrid Retrieval & Passage Citations | Req 1, 4 | `backend/app/retrieval/hybrid.py` | `GET /api/v1/research/{run_id}/evidence` | `backend/tests/test_api_and_workflow.py` |
| `F-03` | 10-Role Multi-Agent Debate | Req 2 | `backend/app/agents/{orchestrator,analysts,debate}.py` | `POST /api/v1/research` | `backend/tests/test_api_and_workflow.py` |
| `F-04` | Probabilistic Forecast & Calibration | Req 3 | `backend/app/agents/debate.py`, `backend/app/forecasting/calibration.py` | `GET /api/v1/calibration` | `backend/tests/test_financial_and_portfolio.py` |
| `F-05` | Rumour, Hype & Prompt-Injection Defense | Req 5 | `backend/app/security/{sanitizer,auth}.py` | `POST /api/v1/shocks/upload`, `GET /api/v1/audit-logs` | `backend/tests/test_security_adversarial.py` |
| `F-06` | Risk-Controlled Virtual INR Paper Portfolio | Req 6, 8 | `backend/app/portfolio/engine.py` | `POST /api/v1/portfolios/{id}/trade` | `backend/tests/test_financial_and_portfolio.py` |
| `F-07` | Simple-Language Summaries & Guardrails | Req 7, 8 | `backend/app/agents/debate.py` | `GET /api/v1/research/{run_id}/forecast` | `backend/tests/test_api_and_workflow.py` |
| `F-08` | Live Market Shock Injection & Diffing | Shock Req | `backend/app/shock/engine.py` | `POST /api/v1/shocks` | `backend/tests/test_security_adversarial.py` |
| `F-09` | Accessible 10-Screen Financial Terminal | Eval E | `frontend/src/App.tsx` | `/` | `frontend/tests/e2e.spec.ts` |
