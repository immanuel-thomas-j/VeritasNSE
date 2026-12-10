import type {
  AskDeskResponse,
  CalibrationReport,
  CompanyInfo,
  DataSourceStatusItem,
  Horizon,
  InvestorProfile,
  PortfolioState,
  PricePoint,
  ResearchRunResult,
  ResearchRunSummary,
  ShockComparisonResult,
  ShockTemplate,
  ShockType,
} from "./types";

const BASE = "/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => fetch("/health").then((r) => r.json()),
  searchCompanies: (q = "", refresh = false) =>
    request<CompanyInfo[]>(`/companies?q=${encodeURIComponent(q)}${refresh ? "&refresh=true" : ""}`),
  getCompanyDetail: (ticker: string) =>
    request<{ company: CompanyInfo; prices: PricePoint[] }>(`/companies/${encodeURIComponent(ticker)}`),
  startResearch: (ticker: string, horizon: Horizon, query: string, investor_profile: InvestorProfile = "MODERATE") =>
    request<ResearchRunResult>("/research", {
      method: "POST",
      body: JSON.stringify({ ticker, horizon, query, investor_profile }),
    }),
  askDesk: (runId: string, question: string) =>
    request<AskDeskResponse>(`/research/${encodeURIComponent(runId)}/ask`, {
      method: "POST",
      body: JSON.stringify({ question }),
    }),
  listResearchRuns: () => request<ResearchRunSummary[]>("/research"),
  getResearchRun: (runId: string) => request<ResearchRunResult>(`/research/${encodeURIComponent(runId)}`),
  getCalibration: () => request<CalibrationReport>("/calibration"),
  listPortfolios: () => request<PortfolioState[]>("/portfolios"),
  createPortfolio: (name: string, initial_cash_inr: number) =>
    request<PortfolioState>("/portfolios", {
      method: "POST",
      body: JSON.stringify({ name, initial_cash_inr }),
    }),
  executePaperTrade: (portfolioId: string, ticker: string, side: "BUY" | "SELL", quantity: number, rationale: string) =>
    request<PortfolioState>(`/portfolios/${encodeURIComponent(portfolioId)}/trade`, {
      method: "POST",
      body: JSON.stringify({ ticker, side, quantity, rationale }),
    }),
  resetPortfolio: (portfolioId: string) =>
    request<PortfolioState>(`/portfolios/${encodeURIComponent(portfolioId)}/reset`, {
      method: "POST",
    }),
  deletePortfolio: (portfolioId: string) =>
    request<{ status: string }>(`/portfolios/${encodeURIComponent(portfolioId)}`, {
      method: "DELETE",
    }),
  clearResearchHistory: () =>
    request<{ status: string }>("/research", { method: "DELETE" }),
  clearShockHistory: () =>
    request<{ status: string }>("/shocks", { method: "DELETE" }),
  getShockTemplates: () => request<ShockTemplate[]>("/shocks/templates"),
  listShocks: () => request<ShockComparisonResult[]>("/shocks"),
  injectShock: (payload: {
    ticker: string;
    shock_type: ShockType;
    title: string;
    content: string;
    source_name: string;
    horizon: Horizon;
  }) =>
    request<ShockComparisonResult>("/shocks", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getSourceStatus: () => request<DataSourceStatusItem[]>("/sources/status"),
};
