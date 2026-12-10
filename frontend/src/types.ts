export type Direction = "UP" | "DOWN" | "NEUTRAL" | "ABSTAIN";
export type Horizon = "7d" | "30d" | "90d";
export type InvestorProfile = "CONSERVATIVE" | "MODERATE" | "AGGRESSIVE";
export type TrustStatus = "TRUSTED" | "UNVERIFIED" | "SUSPICIOUS" | "QUARANTINED_POISONED";
export type DataFreshnessStatus = "LIVE" | "DELAYED" | "HISTORICAL" | "SIMULATION_FIXTURE";
export type ShockType = "REAL_SHOCK" | "FAKE_SHOCK" | "POISONED_DOCUMENT";

export interface CompanyInfo {
  ticker: string;
  name: string;
  sector: string;
  exchange: string;
  benchmark: string;
  market_cap_cr: number | null;
  pe_ratio: number | null;
  roe_pct: number | null;
  debt_to_equity: number | null;
  revenue_growth_yoy_pct: number | null;
  pat_growth_yoy_pct: number | null;
  current_price_inr: number;
  previous_close_inr: number;
  day_change_pct: number;
  data_status: DataFreshnessStatus;
}

export interface PricePoint {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface CitationRef {
  passage_id: string;
  doc_id: string;
  claim: string;
  excerpt: string;
  source_name: string;
  trust_status: TrustStatus;
}

export interface EvidencePassage {
  passage_id: string;
  doc_id: string;
  ticker: string;
  title: string;
  source_name: string;
  source_type: string;
  published_at: string;
  freshness_hours: number;
  credibility_tier: string;
  trust_status: TrustStatus;
  text: string;
  sanitized_text: string;
  injection_flags: string[];
  retrieval_score: number;
  data_status: DataFreshnessStatus;
}

export interface AgentPerspective {
  agent_name: string;
  role: string;
  stance: Direction;
  confidence: number;
  summary: string;
  simple_explanation: string;
  key_points: string[];
  citations: CitationRef[];
  warnings: string[];
  execution_ms: number;
  tokens_used: number;
  tools_used: string[];
}

export interface ForecastResult {
  ticker: string;
  benchmark: string;
  horizon: Horizon;
  direction: Direction;
  probability: number;
  confidence: number;
  abstained: boolean;
  abstention_reason: string | null;
  supporting_evidence: CitationRef[];
  contradicting_evidence: CitationRef[];
  assumptions: string[];
  invalidation_conditions: string[];
  simple_summary: string;
  educational_disclaimer: string;
  timestamp: string;
  data_status: DataFreshnessStatus;
}

export interface RiskAssessment {
  approved_for_paper_trade: boolean;
  recommended_max_allocation_pct: number;
  volatility_annualized_pct: number;
  max_drawdown_pct: number;
  risk_level: string;
  rationale: string;
  guardrails_triggered: string[];
}

export interface ResearchRunResult {
  run_id: string;
  ticker: string;
  company: CompanyInfo;
  horizon: Horizon;
  status: string;
  created_at: string;
  total_duration_ms: number;
  total_tokens_used: number;
  data_status: DataFreshnessStatus;
  evidence: EvidencePassage[];
  contradictions: string[];
  agent_perspectives: AgentPerspective[];
  forecast: ForecastResult;
  risk_assessment: RiskAssessment;
}

export interface ResearchRunSummary {
  run_id: string;
  ticker: string;
  horizon: Horizon;
  direction: Direction;
  probability: number;
  abstained: boolean;
  created_at: string;
  data_status: DataFreshnessStatus;
  total_duration_ms: number;
}

export interface HoldingItem {
  ticker: string;
  name: string;
  sector: string;
  quantity: number;
  avg_entry_price_inr: number;
  current_price_inr: number;
  market_value_inr: number;
  unrealised_pnl_inr: number;
  unrealised_pnl_pct: number;
  weight_pct: number;
}

export interface TransactionItem {
  tx_id: string;
  ticker: string;
  side: string;
  quantity: number;
  price_inr: number;
  total_inr: number;
  timestamp: string;
  rationale: string;
}

export interface StressScenarioResult {
  scenario_name: string;
  description: string;
  estimated_portfolio_impact_pct: number;
  estimated_portfolio_impact_inr: number;
}

export interface RiskAnalyticsResult {
  portfolio_id: string;
  total_value_inr: number;
  cash_pct: number;
  invested_pct: number;
  sector_exposure: Record<string, number>;
  hhi_concentration: number;
  max_single_position_pct: number;
  position_limit_breaches: string[];
  portfolio_volatility_annualized_pct: number;
  max_drawdown_pct: number;
  stress_tests: StressScenarioResult[];
}

export interface PortfolioState {
  portfolio_id: string;
  name: string;
  created_at: string;
  paper_trading_only: boolean;
  disclaimer: string;
  cash_inr: number;
  invested_value_inr: number;
  total_value_inr: number;
  realised_pnl_inr: number;
  unrealised_pnl_inr: number;
  holdings: HoldingItem[];
  transactions: TransactionItem[];
  risk_analytics: RiskAnalyticsResult;
}

export interface ShockTemplate {
  id: string;
  shock_type: ShockType;
  ticker: string;
  title: string;
  source_name: string;
  content: string;
}

export interface ShockComparisonResult {
  shock_id: string;
  ticker: string;
  shock_type: ShockType;
  title: string;
  source_name: string;
  is_synthetic: boolean;
  trust_status: TrustStatus;
  injection_detected: boolean;
  injection_flags: string[];
  created_at: string;
  before_run_id: string;
  after_run_id: string;
  before_direction: Direction;
  after_direction: Direction;
  before_probability: number;
  after_probability: number;
  probability_delta: number;
  outcome_explanation: string;
}

export interface DataSourceStatusItem {
  source_id: string;
  name: string;
  provider_type: string;
  status: DataFreshnessStatus;
  healthy: boolean;
  latency_ms: number;
  last_checked_at: string;
  notes: string;
}

export interface AskDeskResponse {
  run_id: string;
  ticker: string;
  refused: boolean;
  answer: string;
  citations: CitationRef[];
  educational_disclaimer: string;
}

export interface CalibrationReport {
  sample_size: number;
  brier_score: number;
  log_loss: number;
  accuracy: number;
  abstention_rate: number;
  bins: Array<{
    bin_label: string;
    predicted_avg: number;
    observed_freq: number;
    count: number;
  }>;
  methodology_note: string;
}
