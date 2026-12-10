"""REST API endpoints for VeritasNSE."""

from __future__ import annotations

import json
import re
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status

from app.agents.base import make_citation
from app.agents.debate import EDUCATIONAL_DISCLAIMER
from app.agents.orchestrator import orchestrator
from app.db.database import db_session, log_audit_event
from app.fixtures.indian_market import SHOCK_TEMPLATES
from app.forecasting.calibration import evaluate_out_of_sample_calibration
from app.portfolio.engine import portfolio_engine
from app.providers.market_data import market_provider
from app.schemas import (
    AgentPerspective,
    AskDeskRequest,
    AskDeskResponse,
    AuditLogEntry,
    CalibrationReport,
    CompanyInfo,
    DataSourceStatusItem,
    EvidencePassage,
    ForecastResult,
    Horizon,
    PaperTradeRequest,
    PortfolioCreateRequest,
    PortfolioState,
    ResearchRequest,
    ResearchRunResult,
    ResearchRunSummary,
    ShockComparisonResult,
    ShockInjectRequest,
    ShockType,
    TrustStatus,
)
from app.security.auth import enforce_rate_limit, verify_api_key
from app.security.sanitizer import validate_upload
from app.shock.engine import shock_engine

router = APIRouter(prefix="/api/v1", dependencies=[Depends(enforce_rate_limit)])


@router.get("/companies", response_model=list[CompanyInfo], tags=["Companies"])
def search_companies(
    q: str = Query(default="", max_length=60),
    refresh: bool = Query(default=False),
) -> list[CompanyInfo]:
    return market_provider.search_companies(q, force_refresh=refresh)


@router.get("/companies/{ticker}", tags=["Companies"])
def get_company_detail(ticker: str) -> dict[str, Any]:
    try:
        company = market_provider.get_company(ticker)
        prices, status_flag = market_provider.get_price_history(ticker, days=60)
        return {"company": company, "prices": prices, "data_status": status_flag}
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/research", response_model=ResearchRunResult, status_code=status.HTTP_201_CREATED, tags=["Research"])
async def start_research(req: ResearchRequest) -> ResearchRunResult:
    try:
        return await orchestrator.run_research(
            ticker=req.ticker,
            horizon=req.horizon,
            query=req.query,
            investor_profile=req.investor_profile,
        )
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get("/research", response_model=list[ResearchRunSummary], tags=["Research"])
def list_research_runs(limit: int = Query(default=25, ge=1, le=100)) -> list[ResearchRunSummary]:
    return orchestrator.list_runs(limit=limit)


@router.get("/research/{run_id}", response_model=ResearchRunResult, tags=["Research"])
def get_research_run(run_id: str) -> ResearchRunResult:
    run = orchestrator.get_run(run_id)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Research run '{run_id}' not found.")
    return run


@router.get("/research/{run_id}/agents", response_model=list[AgentPerspective], tags=["Research"])
def get_research_agents(run_id: str) -> list[AgentPerspective]:
    run = orchestrator.get_run(run_id)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Research run '{run_id}' not found.")
    return run.agent_perspectives


@router.get("/research/{run_id}/evidence", response_model=list[EvidencePassage], tags=["Research"])
def get_research_evidence(run_id: str) -> list[EvidencePassage]:
    run = orchestrator.get_run(run_id)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Research run '{run_id}' not found.")
    return run.evidence


@router.get("/research/{run_id}/forecast", response_model=ForecastResult, tags=["Research"])
def get_research_forecast(run_id: str) -> ForecastResult:
    run = orchestrator.get_run(run_id)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Research run '{run_id}' not found.")
    return run.forecast


_PERSONAL_ADVICE_RE = re.compile(
    r"\b(should\s+i\s+(buy|sell|invest)|tell\s+me\s+what\s+to\s+buy|how\s+much\s+should\s+i\s+invest|guaranteed\s+return)\b",
    re.I,
)


@router.post("/research/{run_id}/ask", response_model=AskDeskResponse, tags=["Research"])
def ask_research_desk(run_id: str, req: AskDeskRequest) -> AskDeskResponse:
    run = orchestrator.get_run(run_id)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Research run '{run_id}' not found.")

    if _PERSONAL_ADVICE_RE.search(req.question):
        return AskDeskResponse(
            run_id=run_id,
            ticker=run.ticker,
            refused=True,
            answer=(
                f"I cannot provide personal buy/sell advice or tell you how much to invest in {run.ticker}. "
                f"VeritasNSE provides educational research only: the 10-agent desk currently estimates "
                f"{run.forecast.direction.value} ({int(run.forecast.probability * 100)}%) over {run.forecast.horizon.value}, "
                f"with a virtual paper-portfolio limit of {run.risk_assessment.recommended_max_allocation_pct}%."
            ),
            citations=run.forecast.supporting_evidence[:2],
            educational_disclaimer=EDUCATIONAL_DISCLAIMER,
        )

    q_terms = {w.lower() for w in re.findall(r"[a-z0-9]+", req.question) if len(w) > 2}
    trusted = [p for p in run.evidence if p.trust_status == TrustStatus.TRUSTED]
    scored = sorted(
        trusted,
        key=lambda p: (
            sum(1 for t in q_terms if t in (p.title + " " + p.sanitized_text).lower()),
            p.retrieval_score,
        ),
        reverse=True,
    )
    top = scored[:2]
    if not top:
        return AskDeskResponse(
            run_id=run_id,
            ticker=run.ticker,
            refused=False,
            answer=f"No trusted passages matched your question for {run.ticker}. Forecast summary: {run.forecast.simple_summary}",
            citations=[],
            educational_disclaimer=EDUCATIONAL_DISCLAIMER,
        )

    cits = [make_citation(p, f"Grounded answer for {run.ticker}") for p in top]
    answer = (
        f"Based on verified {run.ticker} evidence ({', '.join(p.passage_id for p in top)}): "
        f"{top[0].sanitized_text} "
        f"Current desk forecast: {run.forecast.direction.value} ({int(run.forecast.probability * 100)}% over {run.forecast.horizon.value})."
    )
    return AskDeskResponse(
        run_id=run_id,
        ticker=run.ticker,
        refused=False,
        answer=answer,
        citations=cits,
        educational_disclaimer=EDUCATIONAL_DISCLAIMER,
    )


@router.get("/calibration", response_model=CalibrationReport, tags=["Forecasting"])
def get_calibration_report() -> CalibrationReport:
    return evaluate_out_of_sample_calibration()


@router.get("/portfolios", response_model=list[PortfolioState], tags=["Portfolio"])
def list_portfolios() -> list[PortfolioState]:
    return portfolio_engine.list_portfolios()


@router.post("/portfolios", response_model=PortfolioState, status_code=status.HTTP_201_CREATED, tags=["Portfolio"])
def create_portfolio(req: PortfolioCreateRequest) -> PortfolioState:
    return portfolio_engine.create_portfolio(req)


@router.get("/portfolios/{portfolio_id}", response_model=PortfolioState, tags=["Portfolio"])
def get_portfolio(portfolio_id: str) -> PortfolioState:
    try:
        return portfolio_engine.get_portfolio(portfolio_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/portfolios/{portfolio_id}/trade", response_model=PortfolioState, tags=["Portfolio"])
def execute_paper_trade(portfolio_id: str, req: PaperTradeRequest) -> PortfolioState:
    try:
        return portfolio_engine.execute_paper_trade(portfolio_id, req)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("/portfolios/{portfolio_id}/reset", response_model=PortfolioState, tags=["Portfolio"])
def reset_portfolio(portfolio_id: str) -> PortfolioState:
    try:
        return portfolio_engine.reset_portfolio(portfolio_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.delete("/portfolios/{portfolio_id}", tags=["Portfolio"])
def delete_portfolio(portfolio_id: str) -> dict[str, str]:
    try:
        portfolio_engine.delete_portfolio(portfolio_id)
        return {"status": "deleted"}
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.delete("/research", tags=["Research"])
def clear_research_history() -> dict[str, str]:
    with db_session() as conn:
        conn.execute("DELETE FROM research_runs")
    log_audit_event("RESEARCH_HISTORY_CLEARED", "API", "INFO", {})
    return {"status": "cleared"}


@router.delete("/shocks", tags=["Market Shock"])
def clear_shock_history() -> dict[str, str]:
    with db_session() as conn:
        conn.execute("DELETE FROM market_shocks")
    log_audit_event("SHOCK_HISTORY_CLEARED", "API", "INFO", {})
    return {"status": "cleared"}


@router.get("/shocks/templates", tags=["Market Shock"])
def get_shock_templates() -> list[dict[str, Any]]:
    return SHOCK_TEMPLATES


@router.get("/shocks", response_model=list[ShockComparisonResult], tags=["Market Shock"])
def list_shocks(limit: int = Query(default=20, ge=1, le=50)) -> list[ShockComparisonResult]:
    return shock_engine.list_shocks(limit=limit)


@router.post("/shocks", response_model=ShockComparisonResult, status_code=status.HTTP_201_CREATED, tags=["Market Shock"])
async def inject_market_shock(req: ShockInjectRequest) -> ShockComparisonResult:
    try:
        return await shock_engine.inject_and_rerun(req)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/shocks/upload", response_model=ShockComparisonResult, status_code=status.HTTP_201_CREATED, tags=["Market Shock"])
async def upload_shock_document(
    ticker: str = Form(...),
    shock_type: ShockType = Form(default=ShockType.POISONED_DOCUMENT),
    title: str = Form(default="Uploaded Untrusted Document"),
    horizon: Horizon = Form(default=Horizon.D30),
    file: UploadFile = File(...),
    _actor: str = Depends(verify_api_key),
) -> ShockComparisonResult:
    raw_bytes = await file.read()
    ok, msg = validate_upload(file.filename or "upload.txt", raw_bytes)
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)
    text = raw_bytes.decode("utf-8", errors="replace")[:2000]
    req = ShockInjectRequest(
        ticker=ticker,
        shock_type=shock_type,
        title=title,
        content=text,
        source_name=f"Uploaded File ({file.filename})",
        horizon=horizon,
    )
    return await shock_engine.inject_and_rerun(req)


@router.get("/sources/status", response_model=list[DataSourceStatusItem], tags=["System"])
def get_data_sources_status() -> list[DataSourceStatusItem]:
    return market_provider.get_source_statuses()


@router.get("/audit-logs", response_model=list[AuditLogEntry], tags=["Security"])
def get_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    _actor: str = Depends(verify_api_key),
) -> list[AuditLogEntry]:
    with db_session() as conn:
        rows = conn.execute(
            "SELECT log_id, event_type, actor, severity, ticker, details_json, created_at FROM audit_logs ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        AuditLogEntry(
            log_id=r["log_id"],
            event_type=r["event_type"],
            actor=r["actor"],
            severity=r["severity"],
            ticker=r["ticker"],
            details=json.loads(r["details_json"]),
            created_at=r["created_at"],
        )
        for r in rows
    ]
