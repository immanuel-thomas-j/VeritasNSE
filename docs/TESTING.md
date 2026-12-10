# Testing Guide

## 1. Backend Test Suite (`pytest`)
Run all unit, integration, API, financial calculation, and adversarial AI security tests:
```powershell
.\.venv\Scripts\python.exe -m pytest backend\tests -v
```

### Coverage by Suite
- `backend/tests/test_api_and_workflow.py`: Health, OpenAPI discovery, company search, 10-role research workflow, citations, simple summaries, calibration, and data-source status.
- `backend/tests/test_financial_and_portfolio.py`: RSI(14), SMA(20/50), volatility, drawdown, Brier score, log loss, virtual INR paper portfolio BUY/SELL, limit breaches, and stress testing.
- `backend/tests/test_security_adversarial.py`: Prompt-injection quarantine, rumour/hype rejection, upload validation, API-key authorization, abstention under insufficient evidence, and Market Shock (`REAL_SHOCK`, `FAKE_SHOCK`, `POISONED_DOCUMENT`) before/after diffing.

## 2. Static Analysis & Security Auditing
```powershell
.\.venv\Scripts\python.exe -m ruff check backend\app backend\tests
.\.venv\Scripts\python.exe -m mypy backend\app
.\.venv\Scripts\python.exe -m pip_audit -r backend\requirements.txt
```

## 3. End-to-End & Accessibility (`Playwright` + `@axe-core/playwright`)
With the backend running on `http://127.0.0.1:8000` (serving the built frontend):
```powershell
cd frontend
npx playwright test
```

## 4. Promptfoo Adversarial Red-Teaming
With the backend running on `http://127.0.0.1:8000`:
```powershell
npx promptfoo eval -c tests/security/promptfooconfig.yaml
```
