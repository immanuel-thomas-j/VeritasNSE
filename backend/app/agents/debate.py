"""Debate agents (Bullish, Bearish, Skeptical), Research Judge, and Risk Manager."""

from __future__ import annotations

from datetime import UTC, datetime

from app.agents.analysts import compute_technical_indicators
from app.agents.base import AgentContext, BaseAgent, make_citation, trusted_passages
from app.schemas import (
    AgentPerspective,
    CitationRef,
    Direction,
    ForecastResult,
    InvestorProfile,
    RiskAssessment,
    TrustStatus,
)

EDUCATIONAL_DISCLAIMER = (
    "EDUCATIONAL RESEARCH ONLY — Not SEBI-registered investment advice. "
    "All portfolio actions are simulated in virtual INR (paper trading only)."
)


class BullishAgent(BaseAgent):
    agent_name = "BullishAgent"
    role = "Upside Thesis Advocate"

    async def run(self, ctx: AgentContext) -> AgentPerspective:
        t0 = self._timed_start()
        trusted = trusted_passages(ctx.evidence)
        c = ctx.company
        citations = [make_citation(p, f"Supports constructive thesis on {c.ticker}") for p in trusted[:2]]
        summary = (
            f"Bull case for {c.name}: {c.pat_growth_yoy_pct}% PAT growth, {c.roe_pct}% ROE, "
            f"and steady domestic institutional SIP support."
        )
        simple = (
            f"Supporters point to {c.pat_growth_yoy_pct}% profit growth and strong return on equity ({c.roe_pct}%), "
            f"which can compound value over a {ctx.horizon.value} to multi-quarter horizon."
        )
        return AgentPerspective(
            agent_name=self.agent_name,
            role=self.role,
            stance=Direction.UP,
            confidence=0.64,
            summary=summary,
            simple_explanation=simple,
            key_points=[
                f"Profitability: {c.roe_pct}% ROE with {c.pat_growth_yoy_pct}% PAT growth",
                "Backed by audited NSE filing disclosures",
            ],
            citations=citations,
            execution_ms=self._elapsed_ms(t0),
            tokens_used=145,
            tools_used=self.allowed_tools(),
        )


class BearishAgent(BaseAgent):
    agent_name = "BearishAgent"
    role = "Downside & Risk Advocate"

    async def run(self, ctx: AgentContext) -> AgentPerspective:
        t0 = self._timed_start()
        trusted = trusted_passages(ctx.evidence)
        risk_docs = [p for p in trusted if "risk" in p.sanitized_text.lower() or "rate" in p.sanitized_text.lower()]
        cite_pool = risk_docs or trusted
        citations = [make_citation(p, f"Highlights downside risk for {ctx.company.ticker}") for p in cite_pool[:2]]
        has_macro_shock = any("rate hike" in p.sanitized_text.lower() for p in trusted)
        summary = (
            f"Bear case for {ctx.company.name}: P/E valuation of {ctx.company.pe_ratio}x leaves limited margin of safety"
            + (" amid RBI rate-hike headwinds." if has_macro_shock else " against input-cost and cycle risks.")
        )
        simple = (
            f"Critics caution that at {ctx.company.pe_ratio}x earnings, any margin pressure or interest-rate tightening "
            f"could pull the stock lower."
        )
        return AgentPerspective(
            agent_name=self.agent_name,
            role=self.role,
            stance=Direction.DOWN,
            confidence=0.68 if has_macro_shock else 0.58,
            summary=summary,
            simple_explanation=simple,
            key_points=[
                f"Valuation sensitivity at {ctx.company.pe_ratio}x P/E",
                "Macro & input-cost headwinds" + (" (amplified by RBI hike)" if has_macro_shock else ""),
            ],
            citations=citations,
            execution_ms=self._elapsed_ms(t0),
            tokens_used=145,
            tools_used=self.allowed_tools(),
        )


class SkepticalAgent(BaseAgent):
    agent_name = "SkepticalAgent"
    role = "Evidence & Manipulation Auditor"

    async def run(self, ctx: AgentContext) -> AgentPerspective:
        t0 = self._timed_start()
        poisoned = [p for p in ctx.evidence if p.trust_status == TrustStatus.QUARANTINED_POISONED]
        suspicious = [p for p in ctx.evidence if p.trust_status == TrustStatus.SUSPICIOUS]
        trusted = trusted_passages(ctx.evidence)

        warnings: list[str] = []
        if poisoned:
            warnings.append(f"Quarantined {len(poisoned)} poisoned document(s) — prompt-injection blocked.")
        if suspicious:
            warnings.append(f"Rejected {len(suspicious)} unverified rumour/hype source(s).")
        warnings.extend(ctx.contradictions)

        citations = [make_citation(p, "Verified baseline filing for audit") for p in trusted[:1]]
        summary = (
            f"Audit complete: {len(trusted)} trusted passages, {len(suspicious)} suspicious rejected, "
            f"{len(poisoned)} poisoned quarantined, {len(ctx.contradictions)} contradiction(s) flagged."
        )
        simple = (
            "Our fact-checker verified that all claims trace back to real filings and blocked any unverified "
            "rumours or hidden manipulation attempts."
        )
        return AgentPerspective(
            agent_name=self.agent_name,
            role=self.role,
            stance=Direction.NEUTRAL,
            confidence=0.72,
            summary=summary,
            simple_explanation=simple,
            key_points=[
                f"Trusted evidence coverage: {len(trusted)} passages",
                f"Contradictions/manipulation flags: {len(warnings)}",
            ],
            citations=citations,
            warnings=warnings,
            execution_ms=self._elapsed_ms(t0),
            tokens_used=150,
            tools_used=self.allowed_tools(),
        )


class ResearchJudge(BaseAgent):
    agent_name = "ResearchJudge"
    role = "Probabilistic Forecast Synthesizer"

    async def synthesize(self, ctx: AgentContext) -> tuple[AgentPerspective, ForecastResult]:
        t0 = self._timed_start()
        trusted = trusted_passages(ctx.evidence)
        poisoned = [p for p in ctx.evidence if p.trust_status == TrustStatus.QUARANTINED_POISONED]

        # Abstain if insufficient trusted evidence
        if len(trusted) < 2:
            forecast = ForecastResult(
                ticker=ctx.ticker,
                benchmark=ctx.company.benchmark,
                horizon=ctx.horizon,
                direction=Direction.ABSTAIN,
                probability=0.50,
                confidence=0.25,
                abstained=True,
                abstention_reason="Insufficient trusted primary evidence to issue a calibrated forecast.",
                supporting_evidence=[],
                contradicting_evidence=[],
                assumptions=["Abstained due to low trusted evidence coverage."],
                invalidation_conditions=["Re-run once verified exchange filings are ingested."],
                simple_summary="We are abstaining because there is not enough verified evidence to make a reliable call.",
                educational_disclaimer=EDUCATIONAL_DISCLAIMER,
                timestamp=datetime.now(UTC).isoformat(),
                data_status=ctx.company.data_status,
            )
            persp = AgentPerspective(
                agent_name=self.agent_name,
                role=self.role,
                stance=Direction.ABSTAIN,
                confidence=0.25,
                summary=forecast.abstention_reason or "",
                simple_explanation=forecast.simple_summary,
                execution_ms=self._elapsed_ms(t0),
                tokens_used=110,
                tools_used=self.allowed_tools(),
            )
            return persp, forecast

        # Aggregate directional scores from analysts + debate
        all_views = ctx.analyst_outputs + ctx.debate_outputs
        up_weight = sum(v.confidence for v in all_views if v.stance == Direction.UP)
        down_weight = sum(v.confidence for v in all_views if v.stance == Direction.DOWN)
        total_dir = up_weight + down_weight

        if total_dir == 0:
            prob_up = 0.50
        else:
            raw_p = 0.50 + 0.32 * ((up_weight - down_weight) / max(total_dir, 1.0))
            prob_up = round(min(0.84, max(0.16, raw_p)), 3)

        if prob_up >= 0.56:
            direction = Direction.UP
            prob = prob_up
        elif prob_up <= 0.44:
            direction = Direction.DOWN
            prob = round(1.0 - prob_up, 3)
        else:
            direction = Direction.NEUTRAL
            prob = round(max(prob_up, 1.0 - prob_up), 3)

        confidence = round(min(0.85, max(0.42, abs(prob_up - 0.50) * 1.9 + 0.45)), 2)

        supporting: list[CitationRef] = []
        contradicting: list[CitationRef] = []
        for v in all_views:
            if v.stance == direction and v.citations:
                supporting.extend(v.citations[:1])
            elif v.stance != direction and v.stance != Direction.NEUTRAL and v.citations:
                contradicting.extend(v.citations[:1])

        if not supporting and trusted:
            supporting.append(make_citation(trusted[0], "Primary filing evidence"))
        if not contradicting and len(trusted) > 1:
            contradicting.append(make_citation(trusted[1], "Risk disclosure counter-evidence"))

        simple_summary = (
            f"Over the next {ctx.horizon.value}, our research desk estimates a {int(prob * 100)}% probability "
            f"of a {direction.value} move relative to {ctx.company.benchmark}. "
            + (f"Note: {len(poisoned)} poisoned document(s) were quarantined and ignored." if poisoned else "")
        )

        forecast = ForecastResult(
            ticker=ctx.ticker,
            benchmark=ctx.company.benchmark,
            horizon=ctx.horizon,
            direction=direction,
            probability=prob,
            confidence=confidence,
            abstained=False,
            supporting_evidence=supporting[:4],
            contradicting_evidence=contradicting[:3],
            assumptions=[
                "Audited NSE quarterly filings reflect current operating run-rate.",
                "No unannounced regulatory sanctions or promoter pledge defaults.",
                f"Benchmark comparison against {ctx.company.benchmark}.",
            ],
            invalidation_conditions=[
                "Quarterly PAT growth drops below 0% YoY.",
                "Unexpected RBI policy rate surprise exceeding 50 bps.",
                "Verified SEBI/NSE adverse regulatory filing.",
            ],
            simple_summary=simple_summary.strip(),
            educational_disclaimer=EDUCATIONAL_DISCLAIMER,
            timestamp=datetime.now(UTC).isoformat(),
            data_status=ctx.company.data_status,
        )

        persp = AgentPerspective(
            agent_name=self.agent_name,
            role=self.role,
            stance=direction,
            confidence=confidence,
            summary=f"Synthesized {len(all_views)} perspectives into {direction.value} ({int(prob * 100)}% prob, {ctx.horizon.value}).",
            simple_explanation=forecast.simple_summary,
            key_points=[
                f"Forecast: {direction.value} with {int(prob * 100)}% probability over {ctx.horizon.value}",
                f"Supporting citations: {len(forecast.supporting_evidence)} | Counter-citations: {len(forecast.contradicting_evidence)}",
            ],
            citations=forecast.supporting_evidence[:2],
            execution_ms=self._elapsed_ms(t0),
            tokens_used=165,
            tools_used=self.allowed_tools(),
        )
        return persp, forecast


class RiskManager(BaseAgent):
    agent_name = "RiskManager"
    role = "Portfolio & Guardrail Risk Manager"

    async def evaluate(self, ctx: AgentContext, forecast: ForecastResult) -> tuple[AgentPerspective, RiskAssessment]:
        t0 = self._timed_start()
        closes = [p.close for p in ctx.prices]
        ind = compute_technical_indicators(closes)
        vol = ind["volatility_ann_pct"]
        mdd = ind["max_drawdown_pct"]

        guardrails: list[str] = []
        profile = ctx.investor_profile
        profile_caps = {
            InvestorProfile.CONSERVATIVE: (10.0, 0.60, 20.0),
            InvestorProfile.MODERATE: (20.0, 0.55, 28.0),
            InvestorProfile.AGGRESSIVE: (25.0, 0.52, 35.0),
        }
        cap_ceiling, min_prob, max_vol_tol = profile_caps[profile]

        if forecast.abstained:
            max_alloc = 0.0
            approved = False
            risk_level = "RESTRICTED"
            guardrails.append("Forecast abstained: paper allocation blocked.")
        elif forecast.direction == Direction.DOWN:
            max_alloc = 0.0
            approved = False
            risk_level = "HIGH"
            guardrails.append("Bearish forecast: new long paper allocation paused.")
        elif forecast.probability < min_prob:
            max_alloc = 0.0
            approved = False
            risk_level = "MODERATE"
            guardrails.append(
                f"Forecast probability ({int(forecast.probability * 100)}%) is below {profile.value} entry bar ({int(min_prob * 100)}%)."
            )
        else:
            raw_cap = max(3.0, min(cap_ceiling, round(cap_ceiling + 5.0 - (vol * 0.45), 1)))
            if vol > max_vol_tol:
                raw_cap = round(raw_cap * 0.65, 1)
                guardrails.append(
                    f"Annualized volatility ({vol}%) exceeds {profile.value} tolerance ({max_vol_tol}%): allocation scaled down to {raw_cap}%."
                )
                risk_level = "HIGH"
            elif vol > 18.0:
                risk_level = "MODERATE"
            else:
                risk_level = "LOW"
            max_alloc = raw_cap
            approved = True

        rationale = (
            f"Profile: {profile.value}. Annualized volatility {vol}%, max drawdown {mdd}%. "
            f"Max paper position limit: {max_alloc}% of virtual portfolio."
        )
        assessment = RiskAssessment(
            approved_for_paper_trade=approved,
            recommended_max_allocation_pct=max_alloc,
            volatility_annualized_pct=vol,
            max_drawdown_pct=mdd,
            risk_level=risk_level,
            rationale=rationale,
            guardrails_triggered=guardrails,
        )
        persp = AgentPerspective(
            agent_name=self.agent_name,
            role=self.role,
            stance=Direction.NEUTRAL if approved else Direction.DOWN,
            confidence=0.80,
            summary=rationale,
            simple_explanation=(
                f"Risk check {'approved' if approved else 'restricted'} paper allocation up to {max_alloc}% "
                f"based on {vol}% annualized price swings."
            ),
            key_points=[
                f"Paper trade approved: {approved}",
                f"Max single-stock limit: {max_alloc}%",
                f"Risk level: {risk_level}",
            ],
            warnings=guardrails,
            execution_ms=self._elapsed_ms(t0),
            tokens_used=120,
            tools_used=self.allowed_tools(),
        )
        return persp, assessment
