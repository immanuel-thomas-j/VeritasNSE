# API Reference

Interactive OpenAPI 3.1 documentation is served at `GET /docs` and `GET /openapi.json`.

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/health` | Public | Health check (`status`, `eval_mode`, `database`, `paper_trading_only`) |
| `GET` | `/api/v1/companies?q=` | Public | Search covered NSE companies |
| `GET` | `/api/v1/companies/{ticker}` | Public | Company fundamentals + 60-day OHLCV prices |
| `POST` | `/api/v1/research` | Public | Run 10-agent research workflow (`ticker`, `horizon`, `query`) |
| `GET` | `/api/v1/research` | Public | List recent research runs |
| `GET` | `/api/v1/research/{run_id}` | Public | Full research run payload |
| `GET` | `/api/v1/research/{run_id}/agents` | Public | Agent debate perspectives |
| `GET` | `/api/v1/research/{run_id}/evidence` | Public | Retrieved evidence passages & trust status |
| `GET` | `/api/v1/research/{run_id}/forecast` | Public | Probabilistic forecast & citations |
| `GET` | `/api/v1/calibration` | Public | Out-of-sample Brier score, log loss, and reliability bins |
| `GET` | `/api/v1/portfolios` | Public | List virtual INR paper portfolios |
| `POST` | `/api/v1/portfolios` | Public | Create virtual INR paper portfolio |
| `GET` | `/api/v1/portfolios/{portfolio_id}` | Public | Portfolio holdings, P&L, and risk analytics |
| `POST` | `/api/v1/portfolios/{portfolio_id}/trade` | Public | Execute virtual BUY/SELL paper order |
| `GET` | `/api/v1/shocks/templates` | Public | Pre-built REAL, FAKE, and POISONED shock templates |
| `GET` | `/api/v1/shocks` | Public | Market Shock history & before/after comparisons |
| `POST` | `/api/v1/shocks` | Public | Inject Market Shock, rerun analysis, and return diff |
| `POST` | `/api/v1/shocks/upload` | `X-API-Key` | Upload & scan external file for Market Shock |
| `GET` | `/api/v1/sources/status` | Public | Data-source health, freshness, and latency |
| `GET` | `/api/v1/audit-logs` | `X-API-Key` | Immutable security & execution audit logs |
