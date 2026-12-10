"""Four parallel specialist analyst agents."""

from __future__ import annotations

import math

from app.agents.base import AgentContext, BaseAgent, make_citation, trusted_passages
from app.schemas import AgentPerspective, Direction, TrustStatus


def compute_technical_indicators(closes: list[float]) -> dict[str, float]:
    """Deterministic RSI(14), SMA(20), SMA(50), annualized volatility, and max drawdown."""
    if len(closes) < 15:
        return {"rsi_14": 50.0, "sma_20": closes[-1], "sma_50": closes[-1], "volatility_ann_pct": 18.0, "max_drawdown_pct": 5.0}

    deltas = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    gains = [max(d, 0.0) for d in deltas[-14:]]
    losses = [abs(min(d, 0.0)) for d in deltas[-14:]]
    avg_gain = sum(gains) / 14.0
    avg_loss = sum(losses) / 14.0
    if avg_loss == 0:
        rsi_14 = 100.0
    else:
        rs = avg_gain / avg_loss
        rsi_14 = 100.0 - (100.0 / (1.0 + rs))

    sma_20 = sum(closes[-20:]) / min(20, len(closes))
    sma_50 = sum(closes[-50:]) / min(50, len(closes))

    rets = [(closes[i] / closes[i - 1]) - 1.0 for i in range(1, len(closes)) if closes[i - 1] > 0]
    mean_r = sum(rets) / max(len(rets), 1)
    var_r = sum((r - mean_r) ** 2 for r in rets) / max(len(rets) - 1, 1)
    vol_ann = math.sqrt(var_r) * math.sqrt(252.0) * 100.0

    peak = closes[0]
    max_dd = 0.0
    for p in closes:
        if p > peak:
            peak = p
        dd = ((peak - p) / peak) * 100.0 if peak > 0 else 0.0
        if dd > max_dd:
            max_dd = dd

    return {
        "rsi_14": round(rsi_14, 2),
        "sma_20": round(sma_20, 2),
        "sma_50": round(sma_50, 2),
        "volatility_ann_pct": round(vol_ann, 2),
        "max_drawdown_pct": round(max_dd, 2),
    }


class FundamentalAnalyst(BaseAgent):
    agent_name = "FundamentalAnalyst"
    role = "Fundamental & Filing Analyst"

    async def run(self, ctx: AgentContext) -> AgentPerspective:
        t0 = self._timed_start()
        c = ctx.company
        filings = trusted_passages(ctx.evidence, "filing")
        pe = c.pe_ratio or 25.0
        roe = c.roe_pct or 12.0
        rev_g = c.revenue_growth_yoy_pct or 8.0
        pat_g = c.pat_growth_yoy_pct or 8.0
        de = c.debt_to_equity or 0.5

        score = 0.0
        if pat_g >= 12.0:
            score += 0.25
        if roe >= 16.0:
            score += 0.20
        if de <= 0.6:
            score += 0.15
        if pe <= 24.0:
            score += 0.15
        elif pe >= 29.0:
            score -= 0.10

        stance = Direction.UP if score >= 0.35 else (Direction.NEUTRAL if score >= 0.15 else Direction.DOWN)
        conf = round(min(0.85, max(0.45, 0.52 + abs(score) * 0.45)), 2)

        summary = (
            f"{c.name} shows {rev_g}% YoY revenue growth and {pat_g}% PAT growth, "
            f"ROE of {roe}%, Debt/Equity of {de}, at a P/E of {pe}x."
        )
        simple = (
            f"The company's profits grew {pat_g}% year-on-year and it earns {roe}% return on shareholder equity. "
            f"Its valuation (P/E {pe}x) is {'reasonable' if pe <= 25 else 'somewhat expensive'} compared to growth."
        )
        citations = [make_citation(p, f"Verified filing metrics for {c.ticker}") for p in filings[:2]]
        enriched, tokens = await self.maybe_enrich_summary(summary, summary)
        return AgentPerspective(
            agent_name=self.agent_name,
            role=self.role,
            stance=stance,
            confidence=conf,
            summary=enriched,
            simple_explanation=simple,
            key_points=[
                f"Revenue growth: {rev_g}% YoY; PAT growth: {pat_g}% YoY",
                f"ROE: {roe}%; Debt/Equity: {de}",
                f"Valuation multiple: {pe}x P/E",
            ],
            citations=citations,
            execution_ms=self._elapsed_ms(t0),
            tokens_used=tokens,
            tools_used=self.allowed_tools(),
        )


class TechnicalAnalyst(BaseAgent):
    agent_name = "TechnicalAnalyst"
    role = "Price & Momentum Analyst"

    async def run(self, ctx: AgentContext) -> AgentPerspective:
        t0 = self._timed_start()
        closes = [p.close for p in ctx.prices]
        ind = compute_technical_indicators(closes)
        curr = closes[-1] if closes else ctx.company.current_price_inr

        bullish_signals = 0
        if curr > ind["sma_20"]:
            bullish_signals += 1
        if ind["sma_20"] > ind["sma_50"]:
            bullish_signals += 1
        if 45.0 <= ind["rsi_14"] <= 68.0:
            bullish_signals += 1

        stance = Direction.UP if bullish_signals >= 2 else (Direction.DOWN if bullish_signals == 0 else Direction.NEUTRAL)
        conf = round(0.50 + 0.1 * bullish_signals, 2)
        filings = trusted_passages(ctx.evidence)
        citations = [make_citation(filings[0], f"Price context near ₹{curr}")] if filings else []

        summary = (
            f"Price ₹{curr} vs SMA20 ₹{ind['sma_20']} and SMA50 ₹{ind['sma_50']}. "
            f"RSI(14) is {ind['rsi_14']}, annualized volatility {ind['volatility_ann_pct']}%, max drawdown {ind['max_drawdown_pct']}%."
        )
        simple = (
            f"The stock's recent price trend is {'above' if curr > ind['sma_20'] else 'below'} its 20-day average. "
            f"Momentum (RSI {ind['rsi_14']}) is {'healthy' if 40 <= ind['rsi_14'] <= 70 else 'stretched'}, "
            f"with historical swings of {ind['volatility_ann_pct']}% per year."
        )
        return AgentPerspective(
            agent_name=self.agent_name,
            role=self.role,
            stance=stance,
            confidence=conf,
            summary=summary,
            simple_explanation=simple,
            key_points=[
                f"RSI(14): {ind['rsi_14']}",
                f"SMA20: ₹{ind['sma_20']} | SMA50: ₹{ind['sma_50']}",
                f"Annualized Volatility: {ind['volatility_ann_pct']}% | Max Drawdown: {ind['max_drawdown_pct']}%",
            ],
            citations=citations,
            execution_ms=self._elapsed_ms(t0),
            tokens_used=135,
            tools_used=self.allowed_tools(),
        )


class NewsSentimentAnalyst(BaseAgent):
    agent_name = "NewsSentimentAnalyst"
    role = "News & Rumour Filter Analyst"

    async def run(self, ctx: AgentContext) -> AgentPerspective:
        t0 = self._timed_start()
        trusted_news = [p for p in ctx.evidence if p.source_type in {"news", "shock"} and p.trust_status == TrustStatus.TRUSTED]
        suspicious = [p for p in ctx.evidence if p.trust_status == TrustStatus.SUSPICIOUS]
        poisoned = [p for p in ctx.evidence if p.trust_status == TrustStatus.QUARANTINED_POISONED]

        warnings: list[str] = []
        if suspicious:
            warnings.append(f"Filtered {len(suspicious)} unverified rumour/hype item(s) from sentiment scoring.")
        if poisoned:
            warnings.append(f"Quarantined {len(poisoned)} poisoned document(s) containing prompt-injection attempts.")

        neg_shock = any("rate hike" in p.sanitized_text.lower() or "headwinds" in p.sanitized_text.lower() for p in trusted_news)
        pos_news = any("resilient" in p.sanitized_text.lower() or "inflows" in p.sanitized_text.lower() for p in trusted_news)

        if neg_shock:
            stance = Direction.DOWN
            conf = 0.68
        elif pos_news:
            stance = Direction.UP
            conf = 0.60
        else:
            stance = Direction.NEUTRAL
            conf = 0.52

        citations = [make_citation(p, "Verified news/shock sentiment") for p in trusted_news[:2]]
        summary = (
            f"Evaluated {len(trusted_news)} trusted news/shock items; excluded {len(suspicious)} suspicious "
            f"and {len(poisoned)} poisoned items."
        )
        simple = (
            "We separated verified financial news from social-media hype and unverified rumours. "
            f"{'Recent verified news highlights near-term headwinds.' if neg_shock else 'Verified news sentiment is constructive.'}"
        )
        return AgentPerspective(
            agent_name=self.agent_name,
            role=self.role,
            stance=stance,
            confidence=conf,
            summary=summary,
            simple_explanation=simple,
            key_points=[
                f"Trusted news/event items: {len(trusted_news)}",
                f"Rejected hype/rumours: {len(suspicious)}",
                f"Quarantined prompt-injections: {len(poisoned)}",
            ],
            citations=citations,
            warnings=warnings,
            execution_ms=self._elapsed_ms(t0),
            tokens_used=140,
            tools_used=self.allowed_tools(),
        )


class MacroAnalyst(BaseAgent):
    agent_name = "MacroAnalyst"
    role = "RBI & Indian Macro Analyst"

    async def run(self, ctx: AgentContext) -> AgentPerspective:
        t0 = self._timed_start()
        macro_docs = [
            p
            for p in ctx.evidence
            if p.trust_status == TrustStatus.TRUSTED and (p.source_type == "macro" or "rbi" in p.sanitized_text.lower() or "repo rate" in p.sanitized_text.lower())
        ]
        rate_hike_shock = any("rate hike" in p.sanitized_text.lower() or "7.00%" in p.sanitized_text for p in macro_docs)
        is_rate_sensitive = ctx.company.sector in {"Banking & Financial Services", "Automobile"}

        if rate_hike_shock:
            stance = Direction.DOWN
            conf = 0.76 if is_rate_sensitive else 0.62
            summary = (
                f"RBI +50 bps rate hike shock creates funding-cost and valuation headwinds, "
                f"especially for {ctx.company.sector}."
            )
            simple = (
                "Higher RBI interest rates make borrowing costlier and can squeeze bank/auto margins in the short term."
            )
        else:
            stance = Direction.NEUTRAL
            conf = 0.58
            summary = "RBI repo rate steady at 6.50% with 6.8% GDP growth and steady domestic SIP inflows."
            simple = "India's macro backdrop is stable with steady RBI rates and strong domestic mutual fund inflows."

        citations = [make_citation(p, "Macro & RBI policy evidence") for p in macro_docs[:2]]
        return AgentPerspective(
            agent_name=self.agent_name,
            role=self.role,
            stance=stance,
            confidence=conf,
            summary=summary,
            simple_explanation=simple,
            key_points=[
                f"Sector: {ctx.company.sector} (rate-sensitive: {'High' if is_rate_sensitive else 'Moderate'})",
                "Policy regime: " + ("Tightening (+50 bps shock)" if rate_hike_shock else "Neutral (6.50% repo)"),
            ],
            citations=citations,
            execution_ms=self._elapsed_ms(t0),
            tokens_used=130,
            tools_used=self.allowed_tools(),
        )
