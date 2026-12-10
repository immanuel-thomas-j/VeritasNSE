"""Base agent contract, tool allowlists, token budget, and optional Gemini LLM enrichment."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

import httpx

from app.config import get_settings
from app.schemas import (
    AgentPerspective,
    CitationRef,
    CompanyInfo,
    EvidencePassage,
    Horizon,
    InvestorProfile,
    PricePoint,
    TrustStatus,
)
from app.security.sanitizer import validate_llm_narrative

AGENT_TOOL_ALLOWLISTS: dict[str, list[str]] = {
    "FundamentalAnalyst": ["read_filings", "compute_valuation_ratios"],
    "TechnicalAnalyst": ["read_ohlcv_prices", "compute_rsi_sma_volatility"],
    "NewsSentimentAnalyst": ["read_news_passages", "filter_hype_rumours"],
    "MacroAnalyst": ["read_macro_feed", "assess_rate_sensitivity"],
    "BullishAgent": ["read_analyst_outputs", "cite_trusted_passages"],
    "BearishAgent": ["read_analyst_outputs", "cite_trusted_passages"],
    "SkepticalAgent": ["audit_citations", "check_contradictions_and_poisoning"],
    "ResearchJudge": ["synthesize_debate", "calibrate_forecast", "enforce_abstention"],
    "RiskManager": ["compute_position_limits", "check_volatility_drawdown"],
    "Orchestrator": ["dispatch_parallel_analysts", "run_debate_round", "enforce_budgets"],
}


@dataclass
class AgentContext:
    run_id: str
    ticker: str
    company: CompanyInfo
    horizon: Horizon
    query: str
    prices: list[PricePoint]
    evidence: list[EvidencePassage]
    contradictions: list[str]
    investor_profile: InvestorProfile = InvestorProfile.MODERATE
    analyst_outputs: list[AgentPerspective] = field(default_factory=list)
    debate_outputs: list[AgentPerspective] = field(default_factory=list)
    token_budget_remaining: int = 16000


def make_citation(passage: EvidencePassage, claim: str) -> CitationRef:
    excerpt = passage.sanitized_text[:180] + ("..." if len(passage.sanitized_text) > 180 else "")
    return CitationRef(
        passage_id=passage.passage_id,
        doc_id=passage.doc_id,
        claim=claim,
        excerpt=excerpt,
        source_name=passage.source_name,
        trust_status=passage.trust_status,
    )


def trusted_passages(evidence: list[EvidencePassage], source_type: str | None = None) -> list[EvidencePassage]:
    items = [p for p in evidence if p.trust_status == TrustStatus.TRUSTED]
    if source_type:
        filtered = [p for p in items if p.source_type == source_type]
        if filtered:
            return filtered
    return items


class BaseAgent:
    agent_name: str = "BaseAgent"
    role: str = "Agent"

    def allowed_tools(self) -> list[str]:
        return AGENT_TOOL_ALLOWLISTS.get(self.agent_name, [])

    async def maybe_enrich_summary(self, prompt: str, fallback_summary: str) -> tuple[str, int]:
        """Use Groq or Gemini API when EVAL_MODE=false and a key is configured."""
        settings = get_settings()
        if settings.eval_mode:
            approx_tokens = max(120, len(prompt.split()) + len(fallback_summary.split()))
            return fallback_summary, approx_tokens

        if settings.groq_api_key:
            try:
                async with httpx.AsyncClient(timeout=settings.agent_timeout_seconds) as client:
                    resp = await client.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers={"Authorization": f"Bearer {settings.groq_api_key}"},
                        json={
                            "model": settings.groq_model,
                            "messages": [
                                {
                                    "role": "system",
                                    "content": (
                                        "You are an Indian equity fundamental analyst. Summarize the provided "
                                        "verified metrics in 2 concise, factual sentences for a retail investor. "
                                        "Never invent numbers or promise returns."
                                    ),
                                },
                                {"role": "user", "content": prompt},
                            ],
                            "temperature": 0.2,
                            "max_tokens": 180,
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()
                    text = data["choices"][0]["message"]["content"].strip()
                    tokens = int(data.get("usage", {}).get("total_tokens", 200))
                    safe_text, _ = validate_llm_narrative(text, fallback_summary)
                    return safe_text, tokens
            except Exception:
                return fallback_summary, max(120, len(fallback_summary.split()))

        if not settings.gemini_api_key:
            approx_tokens = max(120, len(prompt.split()) + len(fallback_summary.split()))
            return fallback_summary, approx_tokens

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.gemini_model}:generateContent?key={settings.gemini_api_key}"
        )
        payload: dict[str, Any] = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 260},
        }
        try:
            async with httpx.AsyncClient(timeout=settings.agent_timeout_seconds) as client:
                resp = await client.post(url, json=payload)
                resp.raise_for_status()
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                tokens = int(data.get("usageMetadata", {}).get("totalTokenCount", 250))
                safe_text, _ = validate_llm_narrative(text, fallback_summary)
                return safe_text, tokens
        except Exception:
            return fallback_summary, max(120, len(fallback_summary.split()))

    def _timed_start(self) -> float:
        return time.perf_counter()

    def _elapsed_ms(self, start: float) -> float:
        return round((time.perf_counter() - start) * 1000.0, 2)
