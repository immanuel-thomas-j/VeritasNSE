# Hackathon Compliance Matrix (PROMPTWAVES 2026)

| # | Official Requirement | Implementation | Verification |
|---|---|---|---|
| 1 | Research companies using filings, prices, news & sentiment | `market_provider.py`, `hybrid.py`, `analysts.py` | `test_company_search_and_detail`, `test_full_multi_agent_research_workflow` |
| 2 | At least 3 agents with different viewpoints to debate | 10-role system: 4 Analysts + Bullish + Bearish + Skeptical + Judge + RiskManager + Orchestrator | `test_full_multi_agent_research_workflow` (verifies 9 perspectives + orchestrator logs) |
| 3 | Commit to forecasts with explicit probabilities & horizons | `ResearchJudge.synthesize()` outputs `ForecastResult` (`7d`/`30d`/`90d`, `NIFTY50`, probability, abstention) | `test_full_multi_agent_research_workflow`, `test_judge_abstains_when_insufficient_trusted_evidence` |
| 4 | Cite every factual claim with original document & passage | `CitationRef` (`passage_id`, `doc_id`, `excerpt`, `source_name`) on agent & forecast outputs | `test_full_multi_agent_research_workflow` |
| 5 | Reject rumours, coordinated hype, fake news & malicious instructions | `inspect_document()` + `NewsSentimentAnalyst` + `SkepticalAgent` | `test_prompt_injection_and_rumour_detection`, `test_market_shock_real_fake_and_poisoned` |
| 6 | Manage a risk-controlled paper portfolio | `PaperPortfolioEngine` (virtual INR, position/sector limits, HHI, drawdown, stress tests) | `test_paper_portfolio_lifecycle_and_limits` |
| 7 | Explain findings in simple language | `simple_explanation` on every agent & `simple_summary` on every forecast | `test_full_multi_agent_research_workflow` |
| 8 | Educational guardrails, risk disclosures & paper-trading-only | `EDUCATIONAL_DISCLAIMER`, `paper_trading_only=True`, no real brokerage integration | `test_health_and_openapi`, `test_paper_portfolio_lifecycle_and_limits` |
| 9 | Live Market Shock capability | `MarketShockEngine.inject_and_rerun()` with before/after forecast diffing | `test_market_shock_real_fake_and_poisoned` |
