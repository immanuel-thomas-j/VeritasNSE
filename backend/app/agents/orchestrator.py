"""Async DAG Orchestrator coordinating all 10 agent roles with parallel fan-out."""

from __future__ import annotations

import asyncio
import time
import uuid
from datetime import UTC, datetime

from app.agents.analysts import (
    FundamentalAnalyst,
    MacroAnalyst,
    NewsSentimentAnalyst,
    TechnicalAnalyst,
)
from app.agents.base import AgentContext
from app.agents.debate import (
    BearishAgent,
    BullishAgent,
    ResearchJudge,
    RiskManager,
    SkepticalAgent,
)
from app.config import get_settings
from app.db.database import db_session, log_audit_event
from app.providers.market_data import market_provider
from app.retrieval.hybrid import retrieve_and_verify_evidence
from app.schemas import Horizon, InvestorProfile, ResearchRunResult, ResearchRunSummary


class ResearchOrchestrator:
    """Coordinates parallel analysts -> debate round -> Judge -> Risk Manager."""

    def __init__(self) -> None:
        self.fundamental = FundamentalAnalyst()
        self.technical = TechnicalAnalyst()
        self.news = NewsSentimentAnalyst()
        self.macro = MacroAnalyst()
        self.bull = BullishAgent()
        self.bear = BearishAgent()
        self.skeptic = SkepticalAgent()
        self.judge = ResearchJudge()
        self.risk_mgr = RiskManager()

    async def run_research(
        self,
        ticker: str,
        horizon: Horizon = Horizon.D30,
        query: str = "Comprehensive retail investor research",
        investor_profile: InvestorProfile = InvestorProfile.MODERATE,
        extra_documents: list[dict] | None = None,
        persist: bool = True,
    ) -> ResearchRunResult:
        t_start = time.perf_counter()
        settings = get_settings()
        norm_ticker = market_provider.normalize_ticker(ticker)
        company = market_provider.get_company(norm_ticker)
        prices, price_status = market_provider.get_price_history(norm_ticker, days=60)
        raw_docs = market_provider.get_documents(norm_ticker)
        if extra_documents:
            raw_docs = list(extra_documents) + raw_docs

        evidence, contradictions = retrieve_and_verify_evidence(
            raw_docs=raw_docs,
            query=f"{norm_ticker} {company.name} {query}",
            data_status=company.data_status,
        )

        run_id = f"run-{uuid.uuid4().hex[:12]}"
        ctx = AgentContext(
            run_id=run_id,
            ticker=norm_ticker,
            company=company,
            horizon=horizon,
            query=query,
            prices=prices,
            evidence=evidence,
            contradictions=contradictions,
            investor_profile=investor_profile,
            token_budget_remaining=settings.max_token_budget_per_run,
        )

        logs: list[dict] = []

        # Stage 1: Parallel Analyst Fan-Out
        t_p1 = time.perf_counter()
        analysts_res = await asyncio.gather(
            self.fundamental.run(ctx),
            self.technical.run(ctx),
            self.news.run(ctx),
            self.macro.run(ctx),
        )
        ctx.analyst_outputs = list(analysts_res)
        logs.append({
            "stage": "parallel_analysts",
            "agents": [a.agent_name for a in ctx.analyst_outputs],
            "duration_ms": round((time.perf_counter() - t_p1) * 1000.0, 2),
        })

        # Stage 2: Parallel Adversarial Debate (Bull, Bear, Skeptic)
        t_p2 = time.perf_counter()
        debate_res = await asyncio.gather(
            self.bull.run(ctx),
            self.bear.run(ctx),
            self.skeptic.run(ctx),
        )
        ctx.debate_outputs = list(debate_res)
        logs.append({
            "stage": "adversarial_debate",
            "agents": [d.agent_name for d in ctx.debate_outputs],
            "duration_ms": round((time.perf_counter() - t_p2) * 1000.0, 2),
        })

        # Stage 3: Research Judge Synthesis
        judge_persp, forecast = await self.judge.synthesize(ctx)
        logs.append({
            "stage": "judge_synthesis",
            "direction": forecast.direction.value,
            "probability": forecast.probability,
            "abstained": forecast.abstained,
        })

        # Stage 4: Risk Manager Gate
        risk_persp, risk_assessment = await self.risk_mgr.evaluate(ctx, forecast)
        logs.append({
            "stage": "risk_manager",
            "approved": risk_assessment.approved_for_paper_trade,
            "max_allocation_pct": risk_assessment.recommended_max_allocation_pct,
        })

        all_perspectives = ctx.analyst_outputs + ctx.debate_outputs + [judge_persp, risk_persp]
        total_tokens = sum(p.tokens_used for p in all_perspectives)
        total_ms = round((time.perf_counter() - t_start) * 1000.0, 2)

        result = ResearchRunResult(
            run_id=run_id,
            ticker=norm_ticker,
            company=company,
            horizon=horizon,
            status="COMPLETED",
            created_at=datetime.now(UTC).isoformat(),
            total_duration_ms=total_ms,
            total_tokens_used=total_tokens,
            data_status=price_status,
            evidence=evidence,
            contradictions=contradictions,
            agent_perspectives=all_perspectives,
            forecast=forecast,
            risk_assessment=risk_assessment,
            execution_logs=logs,
        )

        if persist:
            self._save_run(result)
            log_audit_event(
                event_type="RESEARCH_COMPLETED",
                actor="Orchestrator",
                severity="INFO",
                ticker=norm_ticker,
                details={
                    "run_id": run_id,
                    "direction": forecast.direction.value,
                    "probability": forecast.probability,
                    "abstained": forecast.abstained,
                    "duration_ms": total_ms,
                },
            )

        return result

    def _save_run(self, result: ResearchRunResult) -> None:
        with db_session() as conn:
            conn.execute(
                """
                INSERT INTO research_runs (
                    run_id, ticker, horizon, direction, probability, abstained,
                    data_status, total_duration_ms, payload_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result.run_id,
                    result.ticker,
                    result.horizon.value,
                    result.forecast.direction.value,
                    result.forecast.probability,
                    1 if result.forecast.abstained else 0,
                    result.data_status.value,
                    result.total_duration_ms,
                    result.model_dump_json(),
                    result.created_at,
                ),
            )

    def get_run(self, run_id: str) -> ResearchRunResult | None:
        with db_session() as conn:
            row = conn.execute("SELECT payload_json FROM research_runs WHERE run_id = ?", (run_id,)).fetchone()
            if not row:
                return None
            return ResearchRunResult.model_validate_json(row["payload_json"])

    def list_runs(self, limit: int = 25) -> list[ResearchRunSummary]:
        with db_session() as conn:
            rows = conn.execute(
                """
                SELECT run_id, ticker, horizon, direction, probability, abstained,
                       data_status, total_duration_ms, created_at
                FROM research_runs
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            ResearchRunSummary(
                run_id=r["run_id"],
                ticker=r["ticker"],
                horizon=Horizon(r["horizon"]),
                direction=r["direction"],
                probability=r["probability"],
                abstained=bool(r["abstained"]),
                created_at=r["created_at"],
                data_status=r["data_status"],
                total_duration_ms=r["total_duration_ms"],
            )
            for r in rows
        ]


orchestrator = ResearchOrchestrator()
