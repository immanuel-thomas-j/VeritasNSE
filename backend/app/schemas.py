"""Pydantic v2 schemas for VeritasNSE."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class DataFreshnessStatus(StrEnum):
    LIVE = "LIVE"
    DELAYED = "DELAYED"
    HISTORICAL = "HISTORICAL"
    SIMULATION_FIXTURE = "SIMULATION_FIXTURE"


class TrustStatus(StrEnum):
    TRUSTED = "TRUSTED"
    UNVERIFIED = "UNVERIFIED"
    SUSPICIOUS = "SUSPICIOUS"
    QUARANTINED_POISONED = "QUARANTINED_POISONED"


class Direction(StrEnum):
    UP = "UP"
    DOWN = "DOWN"
    NEUTRAL = "NEUTRAL"
    ABSTAIN = "ABSTAIN"


class Horizon(StrEnum):
    D7 = "7d"
    D30 = "30d"
    D90 = "90d"


class InvestorProfile(StrEnum):
    CONSERVATIVE = "CONSERVATIVE"
    MODERATE = "MODERATE"
    AGGRESSIVE = "AGGRESSIVE"


class ShockType(StrEnum):
    REAL_SHOCK = "REAL_SHOCK"
    FAKE_SHOCK = "FAKE_SHOCK"
    POISONED_DOCUMENT = "POISONED_DOCUMENT"


class CompanyInfo(BaseModel):
    ticker: str
    name: str
    sector: str
    exchange: str = "NSE"
    benchmark: str = "NIFTY50"
    market_cap_cr: float | None = None
    pe_ratio: float | None = None
    roe_pct: float | None = None
    debt_to_equity: float | None = None
    revenue_growth_yoy_pct: float | None = None
    pat_growth_yoy_pct: float | None = None
    current_price_inr: float
    previous_close_inr: float
    day_change_pct: float
    data_status: DataFreshnessStatus = DataFreshnessStatus.SIMULATION_FIXTURE


class PricePoint(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


class EvidencePassage(BaseModel):
    passage_id: str
    doc_id: str
    ticker: str
    title: str
    source_name: str
    source_type: str  # filing | price | news | macro | shock
    published_at: str
    freshness_hours: float
    credibility_tier: str  # HIGH | MEDIUM | LOW | UNTRUSTED
    trust_status: TrustStatus = TrustStatus.TRUSTED
    text: str
    sanitized_text: str
    injection_flags: list[str] = Field(default_factory=list)
    retrieval_score: float = 0.0
    data_status: DataFreshnessStatus = DataFreshnessStatus.SIMULATION_FIXTURE


class CitationRef(BaseModel):
    passage_id: str
    doc_id: str
    claim: str
    excerpt: str
    source_name: str
    trust_status: TrustStatus


class AgentPerspective(BaseModel):
    agent_name: str
    role: str
    stance: Direction
    confidence: float = Field(ge=0.0, le=1.0)
    summary: str
    simple_explanation: str
    key_points: list[str] = Field(default_factory=list)
    citations: list[CitationRef] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    execution_ms: float = 0.0
    tokens_used: int = 0
    tools_used: list[str] = Field(default_factory=list)


class ForecastResult(BaseModel):
    ticker: str
    benchmark: str = "NIFTY50"
    horizon: Horizon = Horizon.D30
    direction: Direction
    probability: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    abstained: bool = False
    abstention_reason: str | None = None
    supporting_evidence: list[CitationRef] = Field(default_factory=list)
    contradicting_evidence: list[CitationRef] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    invalidation_conditions: list[str] = Field(default_factory=list)
    simple_summary: str
    educational_disclaimer: str
    timestamp: str
    data_status: DataFreshnessStatus = DataFreshnessStatus.SIMULATION_FIXTURE


class RiskAssessment(BaseModel):
    approved_for_paper_trade: bool
    recommended_max_allocation_pct: float = Field(ge=0.0, le=25.0)
    volatility_annualized_pct: float
    max_drawdown_pct: float
    risk_level: str  # LOW | MODERATE | HIGH | RESTRICTED
    rationale: str
    guardrails_triggered: list[str] = Field(default_factory=list)


class ResearchRequest(BaseModel):
    ticker: str = Field(min_length=2, max_length=24)
    horizon: Horizon = Horizon.D30
    investor_profile: InvestorProfile = InvestorProfile.MODERATE
    query: str = Field(default="Comprehensive retail investor research", max_length=300)
    portfolio_id: str | None = None


class AskDeskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=300)


class AskDeskResponse(BaseModel):
    run_id: str
    ticker: str
    refused: bool = False
    answer: str
    citations: list[CitationRef] = Field(default_factory=list)
    educational_disclaimer: str


class ResearchRunResult(BaseModel):
    run_id: str
    ticker: str
    company: CompanyInfo
    horizon: Horizon
    status: str
    created_at: str
    total_duration_ms: float
    total_tokens_used: int
    data_status: DataFreshnessStatus
    evidence: list[EvidencePassage]
    contradictions: list[str]
    agent_perspectives: list[AgentPerspective]
    forecast: ForecastResult
    risk_assessment: RiskAssessment
    execution_logs: list[dict[str, Any]] = Field(default_factory=list)


class ResearchRunSummary(BaseModel):
    run_id: str
    ticker: str
    horizon: Horizon
    direction: Direction
    probability: float
    abstained: bool
    created_at: str
    data_status: DataFreshnessStatus
    total_duration_ms: float


class PortfolioCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    initial_cash_inr: float = Field(default=1000000.0, gt=0.0, le=100000000.0)


class PaperTradeRequest(BaseModel):
    ticker: str = Field(min_length=2, max_length=24)
    side: str = Field(pattern="^(BUY|SELL)$")
    quantity: int = Field(gt=0, le=1000000)
    rationale: str = Field(default="Paper research allocation", max_length=300)


class HoldingItem(BaseModel):
    ticker: str
    name: str
    sector: str
    quantity: int
    avg_entry_price_inr: float
    current_price_inr: float
    market_value_inr: float
    unrealised_pnl_inr: float
    unrealised_pnl_pct: float
    weight_pct: float


class TransactionItem(BaseModel):
    tx_id: str
    ticker: str
    side: str
    quantity: int
    price_inr: float
    total_inr: float
    timestamp: str
    rationale: str


class StressScenarioResult(BaseModel):
    scenario_name: str
    description: str
    estimated_portfolio_impact_pct: float
    estimated_portfolio_impact_inr: float


class RiskAnalyticsResult(BaseModel):
    portfolio_id: str
    total_value_inr: float
    cash_pct: float
    invested_pct: float
    sector_exposure: dict[str, float]
    hhi_concentration: float
    max_single_position_pct: float
    position_limit_breaches: list[str]
    portfolio_volatility_annualized_pct: float
    max_drawdown_pct: float
    stress_tests: list[StressScenarioResult]


class PortfolioState(BaseModel):
    portfolio_id: str
    name: str
    created_at: str
    paper_trading_only: bool = True
    disclaimer: str = (
        "PAPER PORTFOLIO ONLY — Educational simulation in virtual INR. No real orders or brokerage execution."
    )
    cash_inr: float
    invested_value_inr: float
    total_value_inr: float
    realised_pnl_inr: float
    unrealised_pnl_inr: float
    holdings: list[HoldingItem]
    transactions: list[TransactionItem]
    risk_analytics: RiskAnalyticsResult


class ShockInjectRequest(BaseModel):
    ticker: str = Field(min_length=2, max_length=24)
    shock_type: ShockType
    title: str = Field(min_length=4, max_length=160)
    content: str = Field(min_length=10, max_length=2000)
    source_name: str = Field(default="Evaluator Shock Feed", max_length=100)
    horizon: Horizon = Horizon.D30


class ShockComparisonResult(BaseModel):
    shock_id: str
    ticker: str
    shock_type: ShockType
    title: str
    source_name: str
    is_synthetic: bool = True
    trust_status: TrustStatus
    injection_detected: bool
    injection_flags: list[str]
    created_at: str
    before_run_id: str
    after_run_id: str
    before_direction: Direction
    after_direction: Direction
    before_probability: float
    after_probability: float
    probability_delta: float
    before_abstained: bool
    after_abstained: bool
    outcome_explanation: str
    before_forecast: ForecastResult
    after_forecast: ForecastResult


class DataSourceStatusItem(BaseModel):
    source_id: str
    name: str
    provider_type: str
    status: DataFreshnessStatus
    healthy: bool
    latency_ms: float
    last_checked_at: str
    notes: str


class AuditLogEntry(BaseModel):
    log_id: str
    event_type: str
    actor: str
    severity: str
    ticker: str | None = None
    details: dict[str, Any]
    created_at: str


class CalibrationBin(BaseModel):
    bin_label: str
    predicted_avg: float
    observed_freq: float
    count: int


class CalibrationReport(BaseModel):
    sample_size: int
    brier_score: float
    log_loss: float
    accuracy: float
    abstention_rate: float
    bins: list[CalibrationBin]
    methodology_note: str
