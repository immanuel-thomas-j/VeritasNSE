# Competitive Gap Analysis

This document maps what existing open-source financial research repositories provide versus what the **PROMPTWAVES 2026** Indian Retail Investor AI Research Desk requires.

| Capability | TradingAgents | FinRAG / sec-rag | india-market-mcp / NSE-MCP | **ArthaDesk AI (Ours)** |
|---|---|---|---|---|
| **Indian Market Focus (NSE/RBI/INR)** | No (US equities) | No (SEC EDGAR) | Data only, no research desk | **Yes** — NSE tickers, INR (₹), RBI macro, SEBI/exchange filings |
| **10-Role Multi-Agent Debate** | Partial (trader/risk) | No (single RAG) | No | **Yes** — 4 Analysts + Bull/Bear/Skeptic + Judge + Risk Manager + Orchestrator |
| **Passage-Level Citations** | Weak | Yes (SEC only) | No | **Yes** — Mandatory `passage_id` grounding + contradiction & freshness tracking |
| **Calibrated Probabilistic Forecasts** | No | No | No | **Yes** — Explicit probability, horizon, benchmark, Brier/LogLoss, abstention |
| **Prompt-Injection & Rumour Defense** | No | No | No | **Yes** — Untrusted-data isolation, injection scanner, tool allowlists, audit logs |
| **Live Market Shock & Diffing** | No | No | No | **Yes** — Real Shock, Fake Shock, Poisoned Document injection + before/after diff |
| **Risk-Controlled Paper Portfolio** | Simulated PnL | No | No | **Yes** — Virtual ₹ portfolio, position/sector limits, drawdown, stress tests |
| **Deterministic Eval Mode** | Partial | Partial | No | **Yes** — Full pipeline runs deterministically on labeled fixtures without API keys |
| **WCAG 2.2 AA Accessible Terminal** | CLI / basic | Basic UI | No UI | **Yes** — Semantic HTML, keyboard nav, ARIA, axe-core tested 10-screen UI |
| **AI-Evaluator Machine Manifest** | No | No | No | **Yes** — `docs/feature-manifest.json` + OpenAPI + compliance matrices |
