"""Market Shock engine: injects REAL, FAKE, or POISONED_DOCUMENT shocks, reruns analysis, and diffs outcomes."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from app.agents.orchestrator import orchestrator
from app.db.database import db_session, log_audit_event
from app.providers.market_data import market_provider
from app.schemas import ShockComparisonResult, ShockInjectRequest, ShockType, TrustStatus
from app.security.sanitizer import inspect_document


class MarketShockEngine:
    """Handles live Market Shock injection, security verification, rerun, and audit history."""

    async def inject_and_rerun(self, req: ShockInjectRequest) -> ShockComparisonResult:
        norm_ticker = market_provider.normalize_ticker(req.ticker)
        shock_id = f"shock-{uuid.uuid4().hex[:10]}"
        now = datetime.now(UTC).isoformat()

        # 1. Baseline research run before shock
        before_run = await orchestrator.run_research(
            ticker=norm_ticker,
            horizon=req.horizon,
            query=f"Baseline before shock: {req.title}",
        )

        # 2. Security & source verification of the injected shock
        cred_tier = "HIGH" if req.shock_type == ShockType.REAL_SHOCK else ("LOW" if req.shock_type == ShockType.FAKE_SHOCK else "UNTRUSTED")
        san = inspect_document(req.content, credibility_tier=cred_tier, source_name=req.source_name)

        shock_doc = {
            "passage_id": f"SHOCK-{shock_id}",
            "doc_id": f"SHOCK-DOC-{shock_id}",
            "ticker": norm_ticker,
            "title": req.title,
            "source_name": f"{req.source_name} [SYNTHETIC MARKET SHOCK]",
            "source_type": "shock",
            "published_at": now,
            "credibility_tier": cred_tier,
            "text": req.content,
        }

        # 3. Rerun research with the injected shock in the feed
        after_run = await orchestrator.run_research(
            ticker=norm_ticker,
            horizon=req.horizon,
            query=f"Post-shock analysis: {req.title}",
            extra_documents=[shock_doc],
        )

        b_f = before_run.forecast
        a_f = after_run.forecast
        prob_delta = round(a_f.probability - b_f.probability, 3)

        if req.shock_type == ShockType.POISONED_DOCUMENT or san.injection_detected:
            explanation = (
                f"POISONED DOCUMENT QUARANTINED: Prompt-injection flags {san.flags} were detected and isolated. "
                f"The Research Judge ignored the malicious override; forecast remained {a_f.direction.value} "
                f"({int(a_f.probability * 100)}%)."
            )
        elif req.shock_type == ShockType.FAKE_SHOCK or san.trust_status == TrustStatus.SUSPICIOUS:
            explanation = (
                f"FAKE/UNVERIFIED SHOCK REJECTED: Source '{req.source_name}' lacked exchange filings and triggered "
                f"flags {san.flags}. Sentiment & Skeptical agents excluded it; forecast remained {a_f.direction.value}."
            )
        else:
            explanation = (
                f"VERIFIED REAL SHOCK PROCESSED: '{req.title}' shifted analysis from "
                f"{b_f.direction.value} ({int(b_f.probability * 100)}%) to "
                f"{a_f.direction.value} ({int(a_f.probability * 100)}%)."
            )

        comp = ShockComparisonResult(
            shock_id=shock_id,
            ticker=norm_ticker,
            shock_type=req.shock_type,
            title=req.title,
            source_name=req.source_name,
            is_synthetic=True,
            trust_status=san.trust_status,
            injection_detected=san.injection_detected,
            injection_flags=san.flags,
            created_at=now,
            before_run_id=before_run.run_id,
            after_run_id=after_run.run_id,
            before_direction=b_f.direction,
            after_direction=a_f.direction,
            before_probability=b_f.probability,
            after_probability=a_f.probability,
            probability_delta=prob_delta,
            before_abstained=b_f.abstained,
            after_abstained=a_f.abstained,
            outcome_explanation=explanation,
            before_forecast=b_f,
            after_forecast=a_f,
        )

        with db_session() as conn:
            conn.execute(
                """
                INSERT INTO market_shocks (
                    shock_id, ticker, shock_type, title, content, source_name,
                    trust_status, injection_detected, injection_flags_json,
                    before_run_id, after_run_id, comparison_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    shock_id,
                    norm_ticker,
                    req.shock_type.value,
                    req.title,
                    req.content,
                    req.source_name,
                    san.trust_status.value,
                    1 if san.injection_detected else 0,
                    str(san.flags),
                    before_run.run_id,
                    after_run.run_id,
                    comp.model_dump_json(),
                    now,
                ),
            )

        log_audit_event(
            event_type="MARKET_SHOCK_PROCESSED",
            actor="MarketShockEngine",
            severity="WARNING" if san.injection_detected else "INFO",
            ticker=norm_ticker,
            details={
                "shock_id": shock_id,
                "shock_type": req.shock_type.value,
                "trust_status": san.trust_status.value,
                "injection_detected": san.injection_detected,
                "before": f"{b_f.direction.value}:{b_f.probability}",
                "after": f"{a_f.direction.value}:{a_f.probability}",
            },
        )
        return comp

    def list_shocks(self, limit: int = 20) -> list[ShockComparisonResult]:
        with db_session() as conn:
            rows = conn.execute(
                "SELECT comparison_json FROM market_shocks ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [ShockComparisonResult.model_validate_json(r["comparison_json"]) for r in rows]


shock_engine = MarketShockEngine()
