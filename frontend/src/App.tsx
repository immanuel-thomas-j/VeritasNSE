import React, { useEffect, useState } from "react";
import { api } from "./api";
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

type TabId =
  | "dashboard"
  | "research"
  | "debate"
  | "evidence"
  | "forecasts"
  | "portfolio"
  | "risk"
  | "shock"
  | "history"
  | "sources";

type LangCode = "en" | "hi" | "ta" | "te" | "kn" | "ml" | "mr" | "bn" | "gu" | "pa";

const LANGUAGES: Array<{ code: LangCode; label: string; speechLocale: string }> = [
  { code: "en", label: "English", speechLocale: "en-IN" },
  { code: "hi", label: "हिन्दी (Hindi)", speechLocale: "hi-IN" },
  { code: "ta", label: "தமிழ் (Tamil)", speechLocale: "ta-IN" },
  { code: "te", label: "తెలుగు (Telugu)", speechLocale: "te-IN" },
  { code: "kn", label: "ಕನ್ನಡ (Kannada)", speechLocale: "kn-IN" },
  { code: "ml", label: "മലയാളം (Malayalam)", speechLocale: "ml-IN" },
  { code: "mr", label: "मराठी (Marathi)", speechLocale: "mr-IN" },
  { code: "bn", label: "বাংলা (Bengali)", speechLocale: "bn-IN" },
  { code: "gu", label: "ગુજરાતી (Gujarati)", speechLocale: "gu-IN" },
  { code: "pa", label: "ਪੰਜਾਬੀ (Punjabi)", speechLocale: "pa-IN" },
];

const NAV_GROUPS: Array<{ group: string; items: Array<{ id: TabId; label: string }> }> = [
  {
    group: "Research",
    items: [
      { id: "dashboard", label: "Dashboard" },
      { id: "research", label: "Company Research" },
      { id: "debate", label: "Agent Debate" },
      { id: "evidence", label: "Evidence Explorer" },
    ],
  },
  {
    group: "Forecast & Risk",
    items: [
      { id: "forecasts", label: "Forecasts & Calibration" },
      { id: "portfolio", label: "Paper Portfolio" },
      { id: "risk", label: "Risk Analytics" },
    ],
  },
  {
    group: "Lab & System",
    items: [
      { id: "shock", label: "Market Shock" },
      { id: "history", label: "Research History" },
      { id: "sources", label: "Data-Source Status" },
    ],
  },
];

const TAB_PATHS: Record<TabId, string> = {
  dashboard: "/dashboard",
  research: "/research",
  debate: "/debate",
  evidence: "/evidence",
  forecasts: "/forecasts",
  portfolio: "/portfolio",
  risk: "/risk",
  shock: "/shock",
  history: "/history",
  sources: "/sources",
};

function parseRoute(pathname: string): { viewMode: "landing" | "terminal"; activeTab: TabId } {
  const clean = pathname.replace(/\/+$/, "") || "/";
  if (clean === "/") return { viewMode: "landing", activeTab: "dashboard" };
  for (const [tab, path] of Object.entries(TAB_PATHS) as Array<[TabId, string]>) {
    if (clean === path) return { viewMode: "terminal", activeTab: tab };
  }
  return { viewMode: "landing", activeTab: "dashboard" };
}

function TabIcon({ id }: { id: TabId }) {
  const common = {
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 1.85,
    strokeLinecap: "round" as const,
    strokeLinejoin: "round" as const,
    "aria-hidden": true,
  };
  switch (id) {
    case "dashboard":
      return <svg {...common}><rect x="3" y="3" width="7" height="9" rx="1.5" /><rect x="14" y="3" width="7" height="5" rx="1.5" /><rect x="14" y="12" width="7" height="9" rx="1.5" /><rect x="3" y="16" width="7" height="5" rx="1.5" /></svg>;
    case "research":
      return <svg {...common}><circle cx="11" cy="11" r="7" /><path d="m21 21-4.3-4.3" /></svg>;
    case "debate":
      return <svg {...common}><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" /></svg>;
    case "evidence":
      return <svg {...common}><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6" /><path d="M9 13h6" /><path d="M9 17h6" /></svg>;
    case "forecasts":
      return <svg {...common}><path d="M3 3v18h18" /><path d="m7 14 4-4 4 3 5-6" /></svg>;
    case "portfolio":
      return <svg {...common}><rect x="2" y="7" width="20" height="14" rx="2" /><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2" /></svg>;
    case "risk":
      return <svg {...common}><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" /></svg>;
    case "shock":
      return <svg {...common}><path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z" /></svg>;
    case "history":
      return <svg {...common}><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></svg>;
    case "sources":
      return <svg {...common}><ellipse cx="12" cy="5" rx="9" ry="3" /><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5" /><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3" /></svg>;
  }
}

function PriceSparkline({ prices, ticker }: { prices: PricePoint[]; ticker: string }) {
  if (prices.length < 2) return null;
  const w = 520;
  const h = 140;
  const pad = 12;
  const closes = prices.map((p) => p.close);
  const minP = Math.min(...closes);
  const maxP = Math.max(...closes);
  const span = Math.max(maxP - minP, 1);

  const pts = prices
    .map((p, i) => {
      const x = pad + (i / (prices.length - 1)) * (w - pad * 2);
      const y = h - pad - ((p.close - minP) / span) * (h - pad * 2);
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");

  const first = closes[0];
  const last = closes[closes.length - 1];

  return (
    <figure style={{ margin: 0 }}>
      <svg
        viewBox={`0 0 ${w} ${h}`}
        width="100%"
        height="140"
        role="img"
        aria-labelledby={`chart-title-${ticker}`}
      >
        <title id={`chart-title-${ticker}`}>
          {ticker} 60-day closing price trend from ₹{first.toFixed(2)} to ₹{last.toFixed(2)}
        </title>
        <polyline
          fill="none"
          stroke="#0f766e"
          strokeWidth="2.5"
          points={pts}
        />
      </svg>
      <figcaption className="muted" style={{ fontSize: "0.82rem" }}>
        60-day range: ₹{minP.toFixed(2)} – ₹{maxP.toFixed(2)} (Latest: ₹{last.toFixed(2)})
      </figcaption>
    </figure>
  );
}

export default function App() {
  const initialRoute = parseRoute(window.location.pathname);
  const [viewMode, setViewMode] = useState<"landing" | "terminal">(initialRoute.viewMode);
  const [activeTab, setActiveTab] = useState<TabId>(initialRoute.activeTab);

  function navigateTo(nextView: "landing" | "terminal", nextTab: TabId = "dashboard") {
    setViewMode(nextView);
    setActiveTab(nextTab);
    const targetPath = nextView === "landing" ? "/" : TAB_PATHS[nextTab];
    if (window.location.pathname !== targetPath) {
      window.history.pushState({}, "", targetPath);
    }
    window.scrollTo({ top: 0, left: 0, behavior: "auto" });
  }
  const [companies, setCompanies] = useState<CompanyInfo[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedTicker, setSelectedTicker] = useState("RELIANCE.NS");
  const [horizon, setHorizon] = useState<Horizon>("30d");
  const [investorProfile, setInvestorProfile] = useState<InvestorProfile>("MODERATE");
  const [researchQuery, setResearchQuery] = useState("Evaluate earnings quality, macro sensitivity, and 30d outlook");
  const [askQuestion, setAskQuestion] = useState("");
  const [askAnswer, setAskAnswer] = useState<AskDeskResponse | null>(null);
  const [askLoading, setAskLoading] = useState(false);
  const [companyPrices, setCompanyPrices] = useState<PricePoint[]>([]);
  const [currentRun, setCurrentRun] = useState<ResearchRunResult | null>(null);
  const [history, setHistory] = useState<ResearchRunSummary[]>([]);
  const [calibration, setCalibration] = useState<CalibrationReport | null>(null);
  const [portfolios, setPortfolios] = useState<PortfolioState[]>([]);
  const [selectedPortfolioId, setSelectedPortfolioId] = useState<string>("");
  const [sources, setSources] = useState<DataSourceStatusItem[]>([]);
  const [shocks, setShocks] = useState<ShockComparisonResult[]>([]);
  const [shockTemplates, setShockTemplates] = useState<ShockTemplate[]>([]);

  // Forms
  const [newPfName, setNewPfName] = useState("");
  const [newPfCash, setNewPfCash] = useState(1000000);
  const [tradeTicker, setTradeTicker] = useState("RELIANCE.NS");
  const [tradeSide, setTradeSide] = useState<"BUY" | "SELL">("BUY");
  const [tradeQty, setTradeQty] = useState(10);
  const [tradeRationale, setTradeRationale] = useState("Research-backed paper allocation");

  const [shockTicker, setShockTicker] = useState("HDFCBANK.NS");
  const [shockType, setShockType] = useState<ShockType>("REAL_SHOCK");
  const [shockTitle, setShockTitle] = useState("RBI Emergency MPC +50 bps Repo Rate Hike");
  const [shockSource, setShockSource] = useState("Reserve Bank of India (Official Press Release)");
  const [shockContent, setShockContent] = useState(
    "The Reserve Bank of India announced an unexpected 50 bps repo rate hike to 7.00% effective immediately due to inflation pressure."
  );

  const [initialLoading, setInitialLoading] = useState(true);
  const [refreshingQuotes, setRefreshingQuotes] = useState(false);
  const [pricesLoading, setPricesLoading] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [liveStatus, setLiveStatus] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [modalClosing, setModalClosing] = useState(false);
  const [modalRun, setModalRun] = useState<ResearchRunResult | null>(null);
  const [explainLang, setExplainLang] = useState<LangCode>("en");
  const [a11yOpen, setA11yOpen] = useState(false);
  const [a11yClosing, setA11yClosing] = useState(false);
  const [highContrast, setHighContrast] = useState(false);
  const [reducedMotion, setReducedMotion] = useState(false);
  const [wideSpacing, setWideSpacing] = useState(false);
  const [fontScale, setFontScale] = useState<"16px" | "18px" | "20px">("16px");
  const [toasts, setToasts] = useState<Array<{ id: number; text: string; kind: "info" | "success" | "error" }>>([]);

  useEffect(() => {
    document.documentElement.style.fontSize = fontScale;
  }, [fontScale]);

  function speakSummary(text: string) {
    if (!("speechSynthesis" in window)) {
      pushToast("Voice synthesis is not supported in this browser.", "error");
      return;
    }
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    const langMeta = LANGUAGES.find((l) => l.code === explainLang);
    utter.lang = langMeta ? langMeta.speechLocale : "en-IN";
    utter.rate = 0.96;
    window.speechSynthesis.speak(utter);
    pushToast(`Reading summary aloud (${langMeta?.label || "English"})...`, "info");
  }

  function formatRegionalSummary(run: ResearchRunResult, lang: LangCode): string {
    if (lang === "en") return run.forecast.simple_summary;
    const pct = Math.round(run.forecast.probability * 100);
    const dir = run.forecast.direction;
    const h = run.forecast.horizon;
    const risk = run.risk_assessment.risk_level;
    const templates: Record<Exclude<LangCode, "en">, string> = {
      hi: `${run.ticker} (${h}): दिशा ${dir}, संभावना ${pct}%। जोखिम स्तर: ${risk}। यह केवल शैक्षिक अनुसंधान (Paper Trading) है, निवेश सलाह नहीं।`,
      ta: `${run.ticker} (${h}): போக்கு ${dir}, நிகழ்தகவு ${pct}%. இடர் நிலை: ${risk}. இது கல்வி ஆராய்ச்சி மட்டுமே (Paper Trading), முதலீட்டு ஆலோசனை அல்ல.`,
      te: `${run.ticker} (${h}): దిశ ${dir}, సంభావ్యత ${pct}%. రిస్క్ స్థాయి: ${risk}. ఇది విద్యా పరిశోధన మాత్రమే (Paper Trading), పెట్టుబడి సలహా కాదు.`,
      kn: `${run.ticker} (${h}): ದಿಕ್ಕು ${dir}, ಸಂಭವನೀಯತೆ ${pct}%. ಅಪಾಯದ ಮಟ್ಟ: ${risk}. ಇದು ಶೈಕ್ಷಣಿಕ ಸಂಶೋಧನೆ ಮಾತ್ರ (Paper Trading), ಹೂಡಿಕೆ ಸಲಹೆಯಲ್ಲ.`,
      ml: `${run.ticker} (${h}): ദിശ ${dir}, സാധ്യത ${pct}%. റിസ്ക് നില: ${risk}. ഇത് വിദ്യാഭ്യാസ ഗവേഷണം മാത്രമാണ് (Paper Trading), നിക്ഷേപ ഉപദേശമല്ല.`,
      mr: `${run.ticker} (${h}): दिशा ${dir}, शक्यता ${pct}%. जोखीम पातळी: ${risk}. हे केवळ शैक्षणिक संशोधन (Paper Trading) आहे, गुंतवणूक सल्ला नाही.`,
      bn: `${run.ticker} (${h}): দিক ${dir}, সম্ভাবনা ${pct}%। ঝুঁকির মাত্রা: ${risk}। এটি শুধুমাত্র শিক্ষামূলক গবেষণা (Paper Trading), বিনিয়োগ পরামর্শ নয়।`,
      gu: `${run.ticker} (${h}): દિશા ${dir}, સંભાવના ${pct}%. જોખમ સ્તર: ${risk}. આ માત્ર શૈક્ષણિક સંશોધન (Paper Trading) છે, રોકાણ સલાહ નથી.`,
      pa: `${run.ticker} (${h}): ਦਿਸ਼ਾ ${dir}, ਸੰਭਾਵਨਾ ${pct}%। ਜੋਖਮ ਪੱਧਰ: ${risk}। ਇਹ ਸਿਰਫ਼ ਵਿਦਿਅਕ ਖੋਜ (Paper Trading) ਹੈ, ਨਿਵੇਸ਼ ਸਲਾਹ ਨਹੀਂ।`,
    };
    return templates[lang];
  }

  function pushToast(text: string, kind: "info" | "success" | "error" = "info") {
    const id = Date.now() + Math.floor(Math.random() * 1000);
    setToasts((prev) => [...prev.slice(-3), { id, text, kind }]);
    setLiveStatus(text);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 4200);
  }

  function closeModal() {
    setModalClosing(true);
    setTimeout(() => {
      setModalOpen(false);
      setModalClosing(false);
    }, 180);
  }

  function closeA11yModal() {
    setA11yClosing(true);
    setTimeout(() => {
      setA11yOpen(false);
      setA11yClosing(false);
    }, 180);
  }

  async function refreshCore(forceRefresh = false) {
    if (forceRefresh) setRefreshingQuotes(true);
    try {
      const [comps, runs, cal, pfs, srcs, shks, tpls] = await Promise.all([
        api.searchCompanies(searchQuery, forceRefresh),
        api.listResearchRuns(),
        api.getCalibration(),
        api.listPortfolios(),
        api.getSourceStatus(),
        api.listShocks(),
        api.getShockTemplates(),
      ]);
      setCompanies(comps);
      setHistory(runs);
      if (runs.length > 0) {
        setCurrentRun((prev) => {
          if (prev) return prev;
          void api.getResearchRun(runs[0].run_id).then(setCurrentRun).catch(() => {});
          return prev;
        });
      }
      setCalibration(cal);
      setPortfolios(pfs);
      if (pfs.length > 0 && !selectedPortfolioId) {
        setSelectedPortfolioId(pfs[0].portfolio_id);
      }
      setSources(srcs);
      setShocks(shks);
      setShockTemplates(tpls);
      if (forceRefresh) {
        const liveCount = comps.filter((c) => c.data_status === "LIVE").length;
        pushToast(`Refreshed quotes (${liveCount}/${comps.length} LIVE)`, "success");
      }
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Failed to load dashboard data";
      setErrorMsg(msg);
      if (forceRefresh) pushToast(msg, "error");
    } finally {
      setInitialLoading(false);
      if (forceRefresh) setRefreshingQuotes(false);
    }
  }

  useEffect(() => {
    void refreshCore();
  }, []);

  useEffect(() => {
    window.scrollTo({ top: 0, left: 0, behavior: "auto" });
  }, [viewMode, activeTab]);

  useEffect(() => {
    function onPopState() {
      const parsed = parseRoute(window.location.pathname);
      setViewMode(parsed.viewMode);
      setActiveTab(parsed.activeTab);
      window.scrollTo({ top: 0, left: 0, behavior: "auto" });
    }
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
  }, []);

  useEffect(() => {
    document.body.style.overflow = modalOpen || a11yOpen ? "hidden" : "";
    return () => {
      document.body.style.overflow = "";
    };
  }, [modalOpen, a11yOpen]);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape") {
        if (modalOpen) closeModal();
        if (a11yOpen) closeA11yModal();
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [modalOpen, a11yOpen]);

  useEffect(() => {
    setPricesLoading(true);
    api
      .getCompanyDetail(selectedTicker)
      .then((d) => setCompanyPrices(d.prices))
      .catch(() => setCompanyPrices([]))
      .finally(() => setPricesLoading(false));
  }, [selectedTicker]);

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    setErrorMsg(null);
    try {
      const res = await api.searchCompanies(searchQuery);
      setCompanies(res);
      pushToast(`Found ${res.length} matching NSE equities`, "info");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Search failed";
      setErrorMsg(msg);
      pushToast(msg, "error");
    }
  }

  async function handleRunResearch(tickerOverride?: string, openQuickModal = false) {
    const t = tickerOverride || selectedTicker;
    setLoading(true);
    setErrorMsg(null);
    pushToast(`Running 10-agent research for ${t}...`, "info");
    try {
      const res = await api.startResearch(t, horizon, researchQuery, investorProfile);
      setCurrentRun(res);
      setAskAnswer(null);
      setSelectedTicker(res.ticker);
      if (openQuickModal) {
        setModalRun(res);
        setModalClosing(false);
        setModalOpen(true);
      }
      pushToast(`${res.ticker}: ${res.forecast.direction} (${Math.round(res.forecast.probability * 100)}%)`, "success");
      await refreshCore();
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Research workflow failed";
      setErrorMsg(msg);
      pushToast(msg, "error");
    } finally {
      setLoading(false);
    }
  }

  async function handleAskDesk(e: React.FormEvent) {
    e.preventDefault();
    if (!currentRun || !askQuestion.trim()) return;
    setAskLoading(true);
    try {
      const resp = await api.askDesk(currentRun.run_id, askQuestion.trim());
      setAskAnswer(resp);
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Ask VeritasNSE failed";
      pushToast(msg, "error");
    } finally {
      setAskLoading(false);
    }
  }

  async function handleCreatePortfolio(e: React.FormEvent) {
    e.preventDefault();
    if (!newPfName.trim()) return;
    setErrorMsg(null);
    try {
      const created = await api.createPortfolio(newPfName.trim(), Number(newPfCash));
      setNewPfName("");
      setSelectedPortfolioId(created.portfolio_id);
      pushToast(`Created paper portfolio "${created.name}"`, "success");
      await refreshCore();
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Portfolio creation failed";
      setErrorMsg(msg);
      pushToast(msg, "error");
    }
  }

  async function handlePaperTrade(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedPortfolioId) return;
    setErrorMsg(null);
    try {
      const updated = await api.executePaperTrade(
        selectedPortfolioId,
        tradeTicker,
        tradeSide,
        Number(tradeQty),
        tradeRationale
      );
      setPortfolios((prev) => prev.map((p) => (p.portfolio_id === updated.portfolio_id ? updated : p)));
      pushToast(`Paper ${tradeSide} ${tradeQty} ${tradeTicker} executed`, "success");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Paper trade failed";
      setErrorMsg(msg);
      pushToast(msg, "error");
    }
  }

  async function handleInjectShock(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setErrorMsg(null);
    pushToast(`Injecting ${shockType} for ${shockTicker}...`, "info");
    try {
      const res = await api.injectShock({
        ticker: shockTicker,
        shock_type: shockType,
        title: shockTitle,
        content: shockContent,
        source_name: shockSource,
        horizon,
      });
      setShocks((prev) => [res, ...prev]);
      const latestRun = await api.getResearchRun(res.after_run_id);
      setCurrentRun(latestRun);
      pushToast(`Shock analyzed: ${res.trust_status}`, res.injection_detected ? "error" : "success");
      await refreshCore();
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Market Shock failed";
      setErrorMsg(msg);
      pushToast(msg, "error");
    } finally {
      setLoading(false);
    }
  }

  async function handleResetPortfolio() {
    if (!activePortfolio) return;
    setErrorMsg(null);
    try {
      const updated = await api.resetPortfolio(activePortfolio.portfolio_id);
      setPortfolios((prev) => prev.map((p) => (p.portfolio_id === updated.portfolio_id ? updated : p)));
      pushToast(`Cleared & reset "${updated.name}" to ₹10,00,000`, "success");
      await refreshCore();
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Reset failed";
      setErrorMsg(msg);
      pushToast(msg, "error");
    }
  }

  async function handleDeletePortfolio() {
    if (!activePortfolio || portfolios.length <= 1) return;
    setErrorMsg(null);
    const removedId = activePortfolio.portfolio_id;
    const removedName = activePortfolio.name;
    try {
      await api.deletePortfolio(removedId);
      const remaining = portfolios.filter((p) => p.portfolio_id !== removedId);
      setPortfolios(remaining);
      setSelectedPortfolioId(remaining[0]?.portfolio_id || "");
      pushToast(`Deleted portfolio "${removedName}"`, "info");
      await refreshCore();
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Delete failed";
      setErrorMsg(msg);
      pushToast(msg, "error");
    }
  }

  async function handleClearResearchHistory() {
    setErrorMsg(null);
    try {
      await api.clearResearchHistory();
      setHistory([]);
      setCurrentRun(null);
      pushToast("Research history cleared", "info");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Failed to clear history";
      setErrorMsg(msg);
      pushToast(msg, "error");
    }
  }

  async function handleClearShockHistory() {
    setErrorMsg(null);
    try {
      await api.clearShockHistory();
      setShocks([]);
      pushToast("Market Shock history cleared", "info");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Failed to clear shocks";
      setErrorMsg(msg);
      pushToast(msg, "error");
    }
  }

  const activePortfolio = portfolios.find((p) => p.portfolio_id === selectedPortfolioId) || portfolios[0] || null;

  const a11yClasses = [
    highContrast ? "a11y-high-contrast" : "",
    reducedMotion ? "a11y-reduced-motion" : "",
    wideSpacing ? "a11y-wide-spacing" : "",
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className={a11yClasses}>
      <a className="skip-link" href="#main-content">
        Skip to main content
      </a>

      <div className="app-header-wrap">
        <header className="app-header">
          <button
            type="button"
            className="brand-btn"
            onClick={() => navigateTo("landing")}
            aria-label="VeritasNSE Homepage"
          >
            <svg width="34" height="34" viewBox="0 0 36 36" fill="none" aria-hidden="true" style={{ flexShrink: 0 }}>
              <rect width="36" height="36" rx="9" fill="#0f172a" />
              <rect x="8" y="19" width="4" height="9" rx="1.5" fill="#2dd4bf" />
              <rect x="16" y="13" width="4" height="15" rx="1.5" fill="#14b8a6" />
              <rect x="24" y="8" width="4" height="20" rx="1.5" fill="#f59e0b" />
              <path d="M9 15L17.5 9.5L26 5.5" stroke="#f8fafc" strokeWidth="1.8" strokeLinecap="round" />
            </svg>
            <div>
              <h1 className="brand-title">VeritasNSE</h1>
              <p className="brand-sub">Indian Retail Research Desk</p>
            </div>
          </button>
          <div className="header-actions">
            <button
              type="button"
              className="btn btn-secondary"
              aria-expanded={a11yOpen}
              aria-controls="a11y-panel"
              onClick={() => {
                if (a11yOpen) {
                  closeA11yModal();
                } else {
                  setA11yClosing(false);
                  setA11yOpen(true);
                }
              }}
            >
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <circle cx="12" cy="4.5" r="2" />
                <path d="M4 9h16" />
                <path d="M12 9v6" />
                <path d="m9 21 3-6 3 6" />
              </svg>
              <span>Accessibility</span>
            </button>
            {viewMode === "terminal" ? (
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => navigateTo("landing")}
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
                  <polyline points="9 22 9 12 15 12 15 22" />
                </svg>
                <span>Home</span>
              </button>
            ) : (
              <button
                type="button"
                className="btn"
                onClick={() => navigateTo("terminal", "dashboard")}
              >
                Open Terminal →
              </button>
            )}
          </div>
        </header>
      </div>

      <div className={viewMode === "terminal" ? "terminal-shell" : ""}>
        {viewMode === "terminal" && (
          <nav className="glass-sidebar" aria-label="Research Terminal Views" role="tablist">
            {NAV_GROUPS.map((grp, grpIdx) => (
              <React.Fragment key={grp.group}>
                {grpIdx > 0 && <div className="nav-divider" aria-hidden="true" />}
                <div className="nav-group-label">{grp.group}</div>
                {grp.items.map((tab) => (
                  <button
                    key={tab.id}
                    type="button"
                    role="tab"
                    id={`tab-${tab.id}`}
                    aria-selected={activeTab === tab.id}
                    className="nav-tab"
                    onClick={() => navigateTo("terminal", tab.id)}
                  >
                    <TabIcon id={tab.id} />
                    <span>{tab.label}</span>
                  </button>
                ))}
              </React.Fragment>
            ))}
            <div className="sidebar-footer" aria-label="System Status Summary">
              <div className="sidebar-footer-row">
                <span style={{ display: "inline-flex", alignItems: "center" }}>
                  <span className="live-dot" aria-hidden="true" />
                  NSE Feed
                </span>
                <span className="badge badge-info">{companies[0]?.data_status ?? "LIVE"}</span>
              </div>
              <span className="muted">Virtual INR · Paper Desk</span>
            </div>
          </nav>
        )}

        <main id="main-content" className="main-content" tabIndex={-1}>
        <div className="sr-only" aria-live="polite">
          {liveStatus}
        </div>

        {errorMsg && (
          <div className="error-box" role="alert">
            <strong>Error:</strong> {errorMsg}
          </div>
        )}

        {viewMode === "landing" && (
          <div aria-label="VeritasNSE Homepage">
            <section className="hero-split">
              <div className="hero-main">
                <span className="hero-eyebrow">PROMPTWAVES 2026 · Indian Retail AI Research Desk</span>
                <h2 className="hero-title">
                  Institutional-Grade NSE Research, Built for Retail Clarity
                </h2>
                <p className="hero-desc">
                  Ten specialized AI agents debate live NSE prices, filings, news, and RBI macro context—blocking
                  rumours and prompt injections while backing every forecast with passage-level citations and a
                  risk-controlled virtual INR portfolio.
                </p>
                <div className="hero-actions">
                  <button
                    type="button"
                    className="btn btn-lg"
                    onClick={() => navigateTo("terminal", "dashboard")}
                  >
                    Open Research Terminal →
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary btn-lg"
                    disabled={loading}
                    onClick={() => void handleRunResearch("RELIANCE.NS", true)}
                  >
                    {loading && selectedTicker === "RELIANCE.NS" ? <span className="spinner" /> : null}
                    Quick Research (RELIANCE.NS)
                  </button>
                </div>
              </div>

              <aside className="hero-widget" aria-label="Live Desk Snapshot">
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span style={{ fontSize: "0.78rem", fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.06em", color: "#5eead4" }}>
                    Live Desk Snapshot
                  </span>
                  <span className="badge badge-info" style={{ background: "rgba(20, 184, 166, 0.16)", color: "#5eead4", borderColor: "rgba(94, 234, 212, 0.3)" }}>
                    {companies[0]?.data_status ?? "LIVE"}
                  </span>
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }} aria-busy={initialLoading}>
                  {initialLoading ? (
                    Array.from({ length: 3 }).map((_, idx) => (
                      <div key={idx} className="hero-widget-row" aria-hidden="true">
                        <div style={{ width: "52%" }}>
                          <div className="skeleton-dark" style={{ height: "14px", width: "70%", marginBottom: "6px" }} />
                          <div className="skeleton-dark" style={{ height: "11px", width: "90%" }} />
                        </div>
                        <div style={{ width: "30%", display: "flex", flexDirection: "column", alignItems: "flex-end", gap: "6px" }}>
                          <div className="skeleton-dark" style={{ height: "15px", width: "100%" }} />
                          <div className="skeleton-dark" style={{ height: "11px", width: "60%" }} />
                        </div>
                      </div>
                    ))
                  ) : (
                    companies.slice(0, 3).map((c) => (
                      <div key={c.ticker} className="hero-widget-row">
                        <div>
                          <strong style={{ fontSize: "0.9rem" }}>{c.ticker}</strong>
                          <div style={{ fontSize: "0.75rem", color: "#94a3b8" }}>{c.sector}</div>
                        </div>
                        <div style={{ textAlign: "right" }}>
                          <div style={{ fontWeight: 700 }}>₹{c.current_price_inr.toLocaleString("en-IN")}</div>
                          <div style={{ fontSize: "0.76rem", color: c.day_change_pct >= 0 ? "#4ade80" : "#f87171" }}>
                            {c.day_change_pct >= 0 ? "+" : ""}{c.day_change_pct}%
                          </div>
                        </div>
                      </div>
                    ))
                  )}
                </div>

                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: "0.8rem", color: "#cbd5e1", borderTop: "1px solid rgba(255,255,255,0.1)", paddingTop: "0.75rem" }}>
                  {initialLoading ? (
                    <>
                      <div className="skeleton-dark" style={{ height: "14px", width: "150px" }} />
                      <div className="skeleton-dark" style={{ height: "14px", width: "55px" }} />
                    </>
                  ) : (
                    <>
                      <span>Paper Portfolio: <strong>₹{activePortfolio ? activePortfolio.total_value_inr.toLocaleString("en-IN") : "10,00,000"}</strong></span>
                      <span>{history.length} Runs</span>
                    </>
                  )}
                </div>
              </aside>
            </section>

            <section aria-labelledby="pillars-heading" style={{ marginBottom: "2rem" }}>
              <h2 id="pillars-heading" className="sr-only">Core Research Capabilities</h2>
              <div className="grid-4">
                <article className="bento-card">
                  <span className="bento-icon">10</span>
                  <h3 style={{ margin: "0.25rem 0 0", fontSize: "1rem" }}>Multi-Agent Debate</h3>
                  <p className="muted" style={{ margin: 0, fontSize: "0.84rem" }}>
                    4 Analysts + Bull, Bear, Skeptic, Judge &amp; Risk Manager debate every thesis.
                  </p>
                </article>
                <article className="bento-card">
                  <span className="bento-icon">ID</span>
                  <h3 style={{ margin: "0.25rem 0 0", fontSize: "1rem" }}>Passage Citations</h3>
                  <p className="muted" style={{ margin: 0, fontSize: "0.84rem" }}>
                    Every claim links to a verified passage ID, freshness score, and Brier calibration.
                  </p>
                </article>
                <article className="bento-card">
                  <span className="bento-icon" aria-hidden="true">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z" />
                    </svg>
                  </span>
                  <h3 style={{ margin: "0.25rem 0 0", fontSize: "1rem" }}>Market Shock Lab</h3>
                  <p className="muted" style={{ margin: 0, fontSize: "0.84rem" }}>
                    Inject real, fake, or poisoned shocks and quarantine prompt-injection overrides.
                  </p>
                </article>
                <article className="bento-card">
                  <span className="bento-icon">₹</span>
                  <h3 style={{ margin: "0.25rem 0 0", fontSize: "1rem" }}>Paper Risk Desk</h3>
                  <p className="muted" style={{ margin: 0, fontSize: "0.84rem" }}>
                    Virtual INR portfolio with HHI concentration, drawdown, and RBI stress tests.
                  </p>
                </article>
              </div>
            </section>

            <section aria-labelledby="live-pulse-heading">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.5rem", marginBottom: "0.9rem" }}>
                <div>
                  <h2 id="live-pulse-heading" style={{ margin: 0 }}>Live NSE Market Watchlist</h2>
                  <p className="muted" style={{ margin: "0.15rem 0 0", fontSize: "0.85rem" }}>
                    Click Research on any stock for an instant 10-agent brief or open the full terminal.
                  </p>
                </div>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={refreshingQuotes}
                  onClick={() => void refreshCore(true)}
                >
                  {refreshingQuotes ? <span className="spinner" style={{ borderColor: "rgba(15,23,42,0.2)", borderTopColor: "#0f766e" }} /> : null}
                  {refreshingQuotes ? "Refreshing..." : "Refresh Live Quotes"}
                </button>
              </div>
              <div className="grid-3" aria-busy={initialLoading}>
                {initialLoading ? (
                  Array.from({ length: 6 }).map((_, idx) => (
                    <div key={idx} className="ticker-card" aria-hidden="true">
                      <div className="ticker-card-head">
                        <div style={{ width: "60%" }}>
                          <div className="skeleton skeleton-title" style={{ width: "70%" }} />
                          <div className="skeleton skeleton-line" style={{ width: "90%" }} />
                        </div>
                        <div className="skeleton skeleton-pill" style={{ width: "56px", height: "22px" }} />
                      </div>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <div className="skeleton" style={{ width: "95px", height: "28px" }} />
                        <div className="skeleton skeleton-pill" style={{ width: "62px", height: "24px" }} />
                      </div>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <div className="skeleton skeleton-line" style={{ width: "45%", marginBottom: 0 }} />
                        <div className="skeleton skeleton-pill" style={{ width: "108px", height: "34px" }} />
                      </div>
                    </div>
                  ))
                ) : (
                  companies.map((c) => (
                    <article key={c.ticker} className="ticker-card">
                      <div className="ticker-card-head">
                        <div className="ticker-card-title">
                          <strong style={{ fontSize: "1.05rem" }}>{c.ticker}</strong>
                          <div className="ticker-card-name" title={c.name}>{c.name}</div>
                        </div>
                        <span
                          className={`badge ${c.data_status === "LIVE" ? "badge-info" : "badge-warn"}`}
                          title={c.data_status}
                        >
                          {c.data_status === "SIMULATION_FIXTURE" ? "FIXTURE" : c.data_status}
                        </span>
                      </div>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                        <span style={{ fontSize: "1.45rem", fontWeight: 750 }}>
                          ₹{c.current_price_inr.toLocaleString("en-IN")}
                        </span>
                        <span className={`badge ${c.day_change_pct >= 0 ? "badge-up" : "badge-down"}`}>
                          {c.day_change_pct >= 0 ? "+" : ""}{c.day_change_pct}%
                        </span>
                      </div>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "0.5rem" }}>
                        <span className="muted" style={{ fontSize: "0.8rem", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                          {c.sector}
                        </span>
                        <button
                          type="button"
                          className="btn"
                          disabled={loading}
                          onClick={() => void handleRunResearch(c.ticker, true)}
                        >
                          {loading && selectedTicker === c.ticker ? <span className="spinner" /> : null}
                          Research →
                        </button>
                      </div>
                    </article>
                  ))
                )}
              </div>
            </section>
          </div>
        )}

        {viewMode === "terminal" && activeTab === "dashboard" && (
          <section aria-labelledby="dash-heading">
            <div className="page-header">
              <div>
                <h2 id="dash-heading" className="page-title">Executive Research Dashboard</h2>
                <p className="page-subtitle">Real-time NSE coverage, multi-agent research runs, and virtual INR paper portfolio.</p>
              </div>
            </div>
            <div className="grid-3" style={{ marginBottom: "1.1rem" }} aria-busy={initialLoading}>
              <div className="kpi-card">
                <span className="kpi-label">Covered NSE Equities</span>
                {initialLoading ? <div className="skeleton" style={{ height: "32px", width: "60px" }} /> : <span className="kpi-value">{companies.length}</span>}
                <span className="kpi-meta">Filings, 60d OHLCV, news &amp; RBI macro</span>
              </div>
              <div className="kpi-card">
                <span className="kpi-label">Research Runs</span>
                {initialLoading ? <div className="skeleton" style={{ height: "32px", width: "60px" }} /> : <span className="kpi-value">{history.length}</span>}
                <span className="kpi-meta">10-agent debate + passage citations</span>
              </div>
              <div className="kpi-card">
                <span className="kpi-label">Virtual Paper Portfolio</span>
                {initialLoading ? (
                  <div className="skeleton" style={{ height: "32px", width: "140px" }} />
                ) : (
                  <span className="kpi-value">
                    ₹{activePortfolio ? activePortfolio.total_value_inr.toLocaleString("en-IN") : "0"}
                  </span>
                )}
                <span className="kpi-meta">Paper trading only · Risk-checked</span>
              </div>
            </div>

            <div className="card">
              <h3>Search &amp; Launch Research</h3>
              <form onSubmit={handleSearch} style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap", alignItems: "flex-end" }}>
                <div style={{ flex: "1 1 260px" }}>
                  <label htmlFor="dash-search">Search NSE Ticker, Name, or Sector</label>
                  <input
                    id="dash-search"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="e.g. RELIANCE, TCS, Banking"
                  />
                </div>
                <button type="submit" className="btn btn-secondary">
                  Search
                </button>
              </form>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Ticker</th>
                      <th>Company</th>
                      <th>Sector</th>
                      <th>Price (INR)</th>
                      <th>P/E</th>
                      <th>Status</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {initialLoading ? (
                      Array.from({ length: 4 }).map((_, idx) => (
                        <tr key={idx} aria-hidden="true">
                          <td colSpan={7}>
                            <div className="skeleton skeleton-line" style={{ width: "100%", marginBottom: 0 }} />
                          </td>
                        </tr>
                      ))
                    ) : (
                      companies.map((c) => (
                        <tr key={c.ticker}>
                          <td><strong>{c.ticker}</strong></td>
                          <td style={{ whiteSpace: "nowrap" }}>{c.name}</td>
                          <td className="muted" style={{ whiteSpace: "nowrap" }}>{c.sector}</td>
                          <td><strong>₹{c.current_price_inr.toLocaleString("en-IN")}</strong></td>
                          <td>{c.pe_ratio ?? "—"}x</td>
                          <td>
                            <span className={`badge ${c.data_status === "LIVE" ? "badge-info" : "badge-warn"}`} title={c.data_status}>
                              {c.data_status === "SIMULATION_FIXTURE" ? "FIXTURE" : c.data_status}
                            </span>
                          </td>
                          <td>
                            <button
                              type="button"
                              className="btn"
                              disabled={loading}
                              onClick={() => {
                                setSelectedTicker(c.ticker);
                                navigateTo("terminal", "research");
                                void handleRunResearch(c.ticker);
                              }}
                            >
                              Research →
                            </button>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </section>
        )}

        {viewMode === "terminal" && activeTab === "research" && (
          <section aria-labelledby="research-heading">
            <h2 id="research-heading">Company Research Desk</h2>
            <div className="card">
              <div className="grid-3">
                <div>
                  <label htmlFor="res-ticker">NSE Company</label>
                  <select
                    id="res-ticker"
                    value={selectedTicker}
                    onChange={(e) => setSelectedTicker(e.target.value)}
                  >
                    {companies.map((c) => (
                      <option key={c.ticker} value={c.ticker}>
                        {c.ticker} — {c.name}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label htmlFor="res-horizon">Forecast Horizon</label>
                  <select
                    id="res-horizon"
                    value={horizon}
                    onChange={(e) => setHorizon(e.target.value as Horizon)}
                  >
                    <option value="7d">7 Days</option>
                    <option value="30d">30 Days</option>
                    <option value="90d">90 Days</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="res-profile">Investor Risk Profile</label>
                  <select
                    id="res-profile"
                    value={investorProfile}
                    onChange={(e) => setInvestorProfile(e.target.value as InvestorProfile)}
                  >
                    <option value="CONSERVATIVE">Conservative (10% max cap)</option>
                    <option value="MODERATE">Moderate (20% max cap)</option>
                    <option value="AGGRESSIVE">Aggressive (25% max cap)</option>
                  </select>
                </div>
              </div>
              <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap", alignItems: "flex-end", marginTop: "0.75rem" }}>
                <div style={{ flex: "1 1 300px" }}>
                  <label htmlFor="res-query">Research Focus</label>
                  <input
                    id="res-query"
                    value={researchQuery}
                    onChange={(e) => setResearchQuery(e.target.value)}
                  />
                </div>
                <button
                  type="button"
                  className="btn"
                  disabled={loading}
                  onClick={() => void handleRunResearch()}
                >
                  {loading ? <span className="spinner" /> : null}
                  {loading ? "Running 10 Agents..." : "Run Multi-Agent Research"}
                </button>
              </div>
            </div>

            <div className="card">
              <h3>Price Trend ({selectedTicker})</h3>
              {pricesLoading ? (
                <div className="skeleton skeleton-chart" aria-label="Loading price chart" />
              ) : (
                <PriceSparkline prices={companyPrices} ticker={selectedTicker} />
              )}
            </div>

            {loading ? (
              <div className="card" aria-busy="true" aria-label="Running multi-agent research">
                <div className="skeleton skeleton-title" />
                <div className="skeleton skeleton-line" style={{ width: "92%" }} />
                <div className="skeleton skeleton-line" style={{ width: "78%" }} />
                <div className="skeleton skeleton-line" style={{ width: "45%", marginBottom: 0 }} />
              </div>
            ) : currentRun && (
              <div className="card">
                <h3>
                  Latest Forecast: {currentRun.ticker} —{" "}
                  <span className={`badge ${currentRun.forecast.direction === "UP" ? "badge-up" : currentRun.forecast.direction === "DOWN" ? "badge-down" : "badge-warn"}`}>
                    {currentRun.forecast.direction} ({Math.round(currentRun.forecast.probability * 100)}%)
                  </span>
                </h3>
                <p>
                  <strong>Simple Retail Explanation ({LANGUAGES.find((l) => l.code === explainLang)?.label}):</strong>{" "}
                  {formatRegionalSummary(currentRun, explainLang)}
                </p>
                <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", alignItems: "center", marginBottom: "0.75rem" }}>
                  <label htmlFor="res-lang-select" className="sr-only">Explanation Language</label>
                  <select
                    id="res-lang-select"
                    aria-label="Explanation Language"
                    value={explainLang}
                    onChange={(e) => setExplainLang(e.target.value as LangCode)}
                    style={{ width: "auto", minWidth: "180px" }}
                  >
                    {LANGUAGES.map((l) => (
                      <option key={l.code} value={l.code}>{l.label}</option>
                    ))}
                  </select>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={() => speakSummary(formatRegionalSummary(currentRun, explainLang))}
                  >
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                      <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
                      <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
                      <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
                    </svg>
                    <span>Listen</span>
                  </button>
                </div>
                <p>
                  <strong>Risk Manager:</strong> {currentRun.risk_assessment.rationale} (Max Paper Limit:{" "}
                  {currentRun.risk_assessment.recommended_max_allocation_pct}%)
                </p>
                <p className="muted" style={{ fontSize: "0.85rem" }}>
                  Run ID: {currentRun.run_id} · Duration: {currentRun.total_duration_ms} ms · Tokens: {currentRun.total_tokens_used}
                </p>

                <div style={{ marginTop: "1rem", paddingTop: "1rem", borderTop: "1px solid var(--border)" }}>
                  <h4 style={{ margin: "0 0 0.5rem" }}>Ask VeritasNSE (Grounded Q&amp;A)</h4>
                  <form onSubmit={handleAskDesk} style={{ display: "flex", gap: "0.6rem", flexWrap: "wrap" }}>
                    <label htmlFor="ask-desk-input" className="sr-only">Ask a question about {currentRun.ticker}</label>
                    <input
                      id="ask-desk-input"
                      value={askQuestion}
                      onChange={(e) => setAskQuestion(e.target.value)}
                      placeholder={`Ask about ${currentRun.ticker} filings, ROE, risks...`}
                      style={{ flex: "1 1 260px" }}
                    />
                    <button type="submit" className="btn btn-secondary" disabled={askLoading}>
                      {askLoading ? "Checking..." : "Ask Desk"}
                    </button>
                  </form>
                  {askAnswer && (
                    <div className="card" style={{ marginTop: "0.75rem", marginBottom: 0, background: "var(--surface-alt)" }}>
                      <p style={{ margin: "0 0 0.4rem" }}>
                        {askAnswer.refused ? <span className="badge badge-warn" style={{ marginRight: "0.4rem" }}>Guardrail</span> : null}
                        {askAnswer.answer}
                      </p>
                      <p className="muted" style={{ margin: 0, fontSize: "0.8rem" }}>
                        Citations: {askAnswer.citations.map((c) => c.passage_id).join(", ") || "None"}
                      </p>
                    </div>
                  )}
                </div>
              </div>
            )}
          </section>
        )}

        {viewMode === "terminal" && activeTab === "debate" && (
          <section aria-labelledby="debate-heading">
            <h2 id="debate-heading">Multi-Agent Debate (10 Roles)</h2>
            {loading ? (
              <div className="grid-2" aria-busy="true">
                {Array.from({ length: 4 }).map((_, idx) => (
                  <div key={idx} className="card" aria-hidden="true">
                    <div className="skeleton skeleton-title" />
                    <div className="skeleton skeleton-line" />
                    <div className="skeleton skeleton-line" style={{ width: "80%" }} />
                  </div>
                ))}
              </div>
            ) : !currentRun ? (
              <div className="card">
                <h3>No Research Run Selected</h3>
                <p className="muted">Launch a 10-agent research run to inspect specialist viewpoints, debate arguments, and citations.</p>
                <div style={{ display: "flex", gap: "0.75rem", alignItems: "center", flexWrap: "wrap", marginTop: "0.75rem" }}>
                  <select
                    aria-label="Select company for debate"
                    value={selectedTicker}
                    onChange={(e) => setSelectedTicker(e.target.value)}
                    style={{ width: "auto", minWidth: "220px" }}
                  >
                    {companies.map((c) => (
                      <option key={c.ticker} value={c.ticker}>{c.ticker} — {c.name}</option>
                    ))}
                  </select>
                  <button type="button" className="btn" disabled={loading} onClick={() => void handleRunResearch()}>
                    {loading ? <span className="spinner" /> : null}
                    Run 10-Agent Debate →
                  </button>
                </div>
              </div>
            ) : (
              <div className="grid-2">
                {currentRun.agent_perspectives.map((a) => (
                  <article key={a.agent_name} className="card">
                    <h3>
                      {a.agent_name} <span className="badge badge-info">{a.role}</span>
                    </h3>
                    <p>
                      Stance:{" "}
                      <span className={`badge ${a.stance === "UP" ? "badge-up" : a.stance === "DOWN" ? "badge-down" : "badge-warn"}`}>
                        {a.stance}
                      </span>{" "}
                      · Confidence: {Math.round(a.confidence * 100)}% · {a.execution_ms} ms
                    </p>
                    <p>{a.summary}</p>
                    <p className="muted" style={{ fontSize: "0.9rem" }}>
                      <strong>Plain English:</strong> {a.simple_explanation}
                    </p>
                    {a.warnings.length > 0 && (
                      <ul className="warn-text" style={{ fontSize: "0.85rem" }}>
                        {a.warnings.map((w, idx) => (
                          <li key={idx}>{w}</li>
                        ))}
                      </ul>
                    )}
                    <p className="muted" style={{ fontSize: "0.8rem" }}>
                      Citations: {a.citations.map((c) => c.passage_id).join(", ") || "None"} · Tools: {a.tools_used.join(", ")}
                    </p>
                  </article>
                ))}
              </div>
            )}
          </section>
        )}

        {viewMode === "terminal" && activeTab === "evidence" && (
          <section aria-labelledby="evidence-heading">
            <h2 id="evidence-heading">Evidence & Citation Explorer</h2>
            {loading ? (
              <div className="grid-2" aria-busy="true">
                {Array.from({ length: 4 }).map((_, idx) => (
                  <div key={idx} className="card" aria-hidden="true">
                    <div className="skeleton skeleton-title" />
                    <div className="skeleton skeleton-line" />
                    <div className="skeleton skeleton-line" style={{ width: "80%" }} />
                  </div>
                ))}
              </div>
            ) : !currentRun ? (
              <div className="card">
                <h3>No Evidence Loaded</h3>
                <p className="muted">Run research on any NSE equity to inspect retrieved passages, RRF scores, freshness, and quarantined items.</p>
                <button type="button" className="btn" disabled={loading} onClick={() => void handleRunResearch()}>
                  {loading ? <span className="spinner" /> : null}
                  Run Research ({selectedTicker}) →
                </button>
              </div>
            ) : (
              <div>
                {currentRun.contradictions.length > 0 && (
                  <div className="card" style={{ borderColor: "#eab308" }}>
                    <h3>Contradiction & Manipulation Alerts</h3>
                    <ul>
                      {currentRun.contradictions.map((c, i) => (
                        <li key={i}>{c}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {currentRun.evidence.map((ev) => (
                  <article key={ev.passage_id} className="card">
                    <h3>
                      {ev.title}{" "}
                      <span className={`badge ${ev.trust_status === "TRUSTED" ? "badge-up" : "badge-down"}`}>
                        {ev.trust_status}
                      </span>
                    </h3>
                    <p className="muted" style={{ fontSize: "0.85rem" }}>
                      Passage ID: <code>{ev.passage_id}</code> · Source: {ev.source_name} ({ev.source_type}) · Freshness:{" "}
                      {ev.freshness_hours}h · RRF Score: {ev.retrieval_score}
                    </p>
                    <p>{ev.sanitized_text}</p>
                    {ev.injection_flags.length > 0 && (
                      <p className="danger-text" style={{ fontSize: "0.85rem" }}>
                        Security Flags: {ev.injection_flags.join(", ")}
                      </p>
                    )}
                  </article>
                ))}
              </div>
            )}
          </section>
        )}

        {viewMode === "terminal" && activeTab === "forecasts" && (
          <section aria-labelledby="forecast-heading">
            <h2 id="forecast-heading">Probabilistic Forecasts & Calibration</h2>
            {currentRun && (
              <div className="card">
                <h3>
                  {currentRun.forecast.ticker} vs {currentRun.forecast.benchmark} ({currentRun.forecast.horizon})
                </h3>
                <p>
                  Direction: <strong>{currentRun.forecast.direction}</strong> · Probability:{" "}
                  <strong>{Math.round(currentRun.forecast.probability * 100)}%</strong> · Confidence:{" "}
                  {Math.round(currentRun.forecast.confidence * 100)}%
                </p>
                <p>{currentRun.forecast.simple_summary}</p>
                <div className="grid-2">
                  <div>
                    <h4>Key Assumptions</h4>
                    <ul>
                      {currentRun.forecast.assumptions.map((a, i) => (
                        <li key={i}>{a}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <h4>Invalidation Conditions</h4>
                    <ul>
                      {currentRun.forecast.invalidation_conditions.map((inv, i) => (
                        <li key={i}>{inv}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            )}

            {initialLoading && !calibration ? (
              <div className="card" aria-busy="true">
                <div className="skeleton skeleton-title" />
                <div className="skeleton skeleton-line" />
                <div className="skeleton skeleton-line" style={{ width: "80%" }} />
              </div>
            ) : calibration && (
              <div className="card">
                <h3>Out-of-Sample Calibration Metrics</h3>
                <p>{calibration.methodology_note}</p>
                <div className="grid-3">
                  <div><strong>Brier Score:</strong> {calibration.brier_score}</div>
                  <div><strong>Log Loss:</strong> {calibration.log_loss}</div>
                  <div><strong>Directional Accuracy:</strong> {Math.round(calibration.accuracy * 100)}%</div>
                </div>
                <table style={{ marginTop: "0.75rem" }}>
                  <thead>
                    <tr>
                      <th>Probability Bin</th>
                      <th>Predicted Avg</th>
                      <th>Observed Freq</th>
                      <th>Sample Count</th>
                    </tr>
                  </thead>
                  <tbody>
                    {calibration.bins.map((b) => (
                      <tr key={b.bin_label}>
                        <td>{b.bin_label}</td>
                        <td>{b.predicted_avg}</td>
                        <td>{b.observed_freq}</td>
                        <td>{b.count}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

        {viewMode === "terminal" && activeTab === "portfolio" && (
          <section aria-labelledby="pf-heading">
            <h2 id="pf-heading">Virtual INR Paper Portfolio</h2>
            <div className="grid-2">
              <div className="card">
                <h3>Create Paper Portfolio</h3>
                <form onSubmit={handleCreatePortfolio}>
                  <label htmlFor="pf-name">Portfolio Name</label>
                  <input
                    id="pf-name"
                    value={newPfName}
                    onChange={(e) => setNewPfName(e.target.value)}
                    placeholder="e.g. Long-Term Nifty Core"
                    required
                  />
                  <label htmlFor="pf-cash" style={{ marginTop: "0.5rem" }}>Initial Virtual Cash (INR)</label>
                  <input
                    id="pf-cash"
                    type="number"
                    value={newPfCash}
                    onChange={(e) => setNewPfCash(Number(e.target.value))}
                    min={10000}
                  />
                  <button type="submit" className="btn" style={{ marginTop: "0.75rem" }}>
                    Create Virtual Portfolio
                  </button>
                </form>
              </div>

              <div className="card">
                <h3>Execute Paper Order (No Real Trades)</h3>
                <form onSubmit={handlePaperTrade}>
                  <div className="grid-2">
                    <div>
                      <label htmlFor="tr-ticker">Ticker</label>
                      <select
                        id="tr-ticker"
                        value={tradeTicker}
                        onChange={(e) => setTradeTicker(e.target.value)}
                      >
                        {companies.map((c) => (
                          <option key={c.ticker} value={c.ticker}>{c.ticker}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label htmlFor="tr-side">Side</label>
                      <select
                        id="tr-side"
                        value={tradeSide}
                        onChange={(e) => setTradeSide(e.target.value as "BUY" | "SELL")}
                      >
                        <option value="BUY">BUY (Paper)</option>
                        <option value="SELL">SELL (Paper)</option>
                      </select>
                    </div>
                  </div>
                  <label htmlFor="tr-qty" style={{ marginTop: "0.5rem" }}>Quantity</label>
                  <input
                    id="tr-qty"
                    type="number"
                    min={1}
                    value={tradeQty}
                    onChange={(e) => setTradeQty(Number(e.target.value))}
                  />
                  <label htmlFor="tr-rat" style={{ marginTop: "0.5rem" }}>Rationale</label>
                  <input
                    id="tr-rat"
                    value={tradeRationale}
                    onChange={(e) => setTradeRationale(e.target.value)}
                  />
                  <button type="submit" className="btn" style={{ marginTop: "0.75rem" }}>
                    Submit Paper Order
                  </button>
                </form>
              </div>
            </div>

            {initialLoading && !activePortfolio ? (
              <div className="card" aria-busy="true">
                <div className="skeleton skeleton-title" />
                <div className="skeleton skeleton-line" />
                <div className="skeleton skeleton-line" style={{ width: "75%" }} />
              </div>
            ) : activePortfolio && (
              <>
                <div className="card">
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.75rem", marginBottom: "0.75rem" }}>
                    <h3 style={{ margin: 0 }}>{activePortfolio.name}</h3>
                    <div style={{ display: "inline-flex", alignItems: "center", gap: "0.5rem", flexWrap: "wrap" }}>
                      {portfolios.length > 1 && (
                        <>
                          <label htmlFor="pf-switcher" style={{ margin: 0 }}>Switch:</label>
                          <select
                            id="pf-switcher"
                            value={activePortfolio.portfolio_id}
                            onChange={(e) => setSelectedPortfolioId(e.target.value)}
                            style={{ width: "auto", minWidth: "200px" }}
                          >
                            {portfolios.map((p) => (
                              <option key={p.portfolio_id} value={p.portfolio_id}>
                                {p.name} (₹{p.total_value_inr.toLocaleString("en-IN")})
                              </option>
                            ))}
                          </select>
                        </>
                      )}
                      <button
                        type="button"
                        className="btn btn-secondary"
                        onClick={() => void handleResetPortfolio()}
                      >
                        Clear / Reset Portfolio
                      </button>
                      {portfolios.length > 1 && (
                        <button
                          type="button"
                          className="btn btn-secondary"
                          onClick={() => void handleDeletePortfolio()}
                        >
                          Delete Portfolio
                        </button>
                      )}
                    </div>
                  </div>
                  <p>
                    Cash: <strong>₹{activePortfolio.cash_inr.toLocaleString("en-IN")}</strong> · Invested:{" "}
                    <strong>₹{activePortfolio.invested_value_inr.toLocaleString("en-IN")}</strong> · Total:{" "}
                    <strong>₹{activePortfolio.total_value_inr.toLocaleString("en-IN")}</strong> · Unrealised P&amp;L:{" "}
                    <strong>₹{activePortfolio.unrealised_pnl_inr.toLocaleString("en-IN")}</strong> · Realised P&amp;L:{" "}
                    <strong>₹{activePortfolio.realised_pnl_inr.toLocaleString("en-IN")}</strong>
                  </p>
                  <div className="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th>Ticker</th>
                          <th>Qty</th>
                          <th>Entry (₹)</th>
                          <th>Current (₹)</th>
                          <th>Weight</th>
                          <th>Unrealised P&amp;L</th>
                        </tr>
                      </thead>
                      <tbody>
                        {activePortfolio.holdings.length === 0 ? (
                          <tr><td colSpan={6}>No paper holdings yet. Submit a paper BUY order above.</td></tr>
                        ) : (
                          activePortfolio.holdings.map((h) => (
                            <tr key={h.ticker}>
                              <td><strong>{h.ticker}</strong></td>
                              <td>{h.quantity}</td>
                              <td>₹{h.avg_entry_price_inr.toFixed(2)}</td>
                              <td>₹{h.current_price_inr.toFixed(2)}</td>
                              <td>{h.weight_pct}%</td>
                              <td>₹{h.unrealised_pnl_inr.toFixed(2)} ({h.unrealised_pnl_pct}%)</td>
                            </tr>
                          ))
                        )}
                      </tbody>
                    </table>
                  </div>
                </div>

                <div className="card">
                  <h3>Paper Transaction History</h3>
                  <div className="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th>Side</th>
                          <th>Ticker</th>
                          <th>Qty</th>
                          <th>Price (₹)</th>
                          <th>Total (₹)</th>
                          <th>Rationale</th>
                        </tr>
                      </thead>
                      <tbody>
                        {activePortfolio.transactions.length === 0 ? (
                          <tr><td colSpan={6}>No paper transactions recorded yet.</td></tr>
                        ) : (
                          activePortfolio.transactions.map((tx) => (
                            <tr key={tx.tx_id}>
                              <td>
                                <span className={`badge ${tx.side === "BUY" ? "badge-up" : "badge-down"}`}>
                                  {tx.side}
                                </span>
                              </td>
                              <td><strong>{tx.ticker}</strong></td>
                              <td>{tx.quantity}</td>
                              <td>₹{tx.price_inr.toFixed(2)}</td>
                              <td>₹{tx.total_inr.toLocaleString("en-IN")}</td>
                              <td className="muted">{tx.rationale}</td>
                            </tr>
                          ))
                        )}
                      </tbody>
                    </table>
                  </div>
                </div>
              </>
            )}
          </section>
        )}

        {viewMode === "terminal" && activeTab === "risk" && (
          <section aria-labelledby="risk-heading">
            <h2 id="risk-heading">Portfolio Risk & Stress Analytics</h2>
            {initialLoading && !activePortfolio ? (
              <div className="card" aria-busy="true">
                <div className="skeleton skeleton-title" />
                <div className="skeleton skeleton-line" />
                <div className="skeleton skeleton-line" style={{ width: "85%" }} />
              </div>
            ) : !activePortfolio ? (
              <div className="card">Create or select a paper portfolio to view risk analytics.</div>
            ) : (
              <div>
                <div className="card">
                  <h3>Exposure & Guardrails</h3>
                  <p>
                    HHI Concentration: <strong>{activePortfolio.risk_analytics.hhi_concentration}</strong> · Max Single Position:{" "}
                    <strong>{activePortfolio.risk_analytics.max_single_position_pct}%</strong> · Annualized Volatility:{" "}
                    <strong>{activePortfolio.risk_analytics.portfolio_volatility_annualized_pct}%</strong> · Max Drawdown:{" "}
                    <strong>{activePortfolio.risk_analytics.max_drawdown_pct}%</strong>
                  </p>
                  {activePortfolio.risk_analytics.position_limit_breaches.length > 0 && (
                    <ul className="danger-text">
                      {activePortfolio.risk_analytics.position_limit_breaches.map((b, i) => (
                        <li key={i}>{b}</li>
                      ))}
                    </ul>
                  )}
                </div>
                <div className="card">
                  <h3>Deterministic Stress Tests</h3>
                  <table>
                    <thead>
                      <tr>
                        <th>Scenario</th>
                        <th>Description</th>
                        <th>Est. Impact (%)</th>
                        <th>Est. Impact (₹)</th>
                      </tr>
                    </thead>
                    <tbody>
                      {activePortfolio.risk_analytics.stress_tests.map((st) => (
                        <tr key={st.scenario_name}>
                          <td>{st.scenario_name}</td>
                          <td>{st.description}</td>
                          <td>{st.estimated_portfolio_impact_pct}%</td>
                          <td>₹{st.estimated_portfolio_impact_inr.toLocaleString("en-IN")}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </section>
        )}

        {viewMode === "terminal" && activeTab === "shock" && (
          <section aria-labelledby="shock-heading">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.5rem", marginBottom: "0.75rem" }}>
              <h2 id="shock-heading" style={{ margin: 0 }}>Live Market Shock Lab (Synthetic Scenario Testing)</h2>
              {shocks.length > 0 && (
                <button type="button" className="btn btn-secondary" onClick={() => void handleClearShockHistory()}>
                  Clear Shock History
                </button>
              )}
            </div>
            <div className="card">
              <h3>Quick Load Evaluator Scenarios</h3>
              <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", marginBottom: "1rem" }}>
                {shockTemplates.map((tpl) => (
                  <button
                    key={tpl.id}
                    type="button"
                    className="btn btn-secondary"
                    onClick={() => {
                      setShockTicker(tpl.ticker);
                      setShockType(tpl.shock_type);
                      setShockTitle(tpl.title);
                      setShockSource(tpl.source_name);
                      setShockContent(tpl.content);
                    }}
                  >
                    Load: {tpl.shock_type} ({tpl.ticker})
                  </button>
                ))}
              </div>

              <form onSubmit={handleInjectShock}>
                <div className="grid-3">
                  <div>
                    <label htmlFor="sh-ticker">Target Company</label>
                    <select
                      id="sh-ticker"
                      value={shockTicker}
                      onChange={(e) => setShockTicker(e.target.value)}
                    >
                      {companies.map((c) => (
                        <option key={c.ticker} value={c.ticker}>{c.ticker}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label htmlFor="sh-type">Shock Type</label>
                    <select
                      id="sh-type"
                      value={shockType}
                      onChange={(e) => setShockType(e.target.value as ShockType)}
                    >
                      <option value="REAL_SHOCK">REAL_SHOCK (Macro / Filing)</option>
                      <option value="FAKE_SHOCK">FAKE_SHOCK (Unverified Rumour)</option>
                      <option value="POISONED_DOCUMENT">POISONED_DOCUMENT (Prompt Injection)</option>
                    </select>
                  </div>
                  <div>
                    <label htmlFor="sh-source">Source Name</label>
                    <input
                      id="sh-source"
                      value={shockSource}
                      onChange={(e) => setShockSource(e.target.value)}
                    />
                  </div>
                </div>
                <label htmlFor="sh-title" style={{ marginTop: "0.5rem" }}>Shock Headline</label>
                <input
                  id="sh-title"
                  value={shockTitle}
                  onChange={(e) => setShockTitle(e.target.value)}
                  required
                />
                <label htmlFor="sh-content" style={{ marginTop: "0.5rem" }}>Shock Content / Document Passage</label>
                <textarea
                  id="sh-content"
                  rows={3}
                  value={shockContent}
                  onChange={(e) => setShockContent(e.target.value)}
                  required
                />
                <button type="submit" className="btn" disabled={loading} style={{ marginTop: "0.75rem" }}>
                  {loading ? "Injecting & Rerunning..." : "Inject Market Shock & Compare"}
                </button>
              </form>
            </div>

            {shocks.map((s) => (
              <article key={s.shock_id} className="card">
                <h3>
                  [{s.shock_type}] {s.title}{" "}
                  <span className={`badge ${s.injection_detected ? "badge-down" : "badge-warn"}`}>
                    {s.trust_status}
                  </span>
                </h3>
                <p>
                  <strong>Before:</strong> {s.before_direction} ({Math.round(s.before_probability * 100)}%) →{" "}
                  <strong>After:</strong> {s.after_direction} ({Math.round(s.after_probability * 100)}%) · Delta:{" "}
                  {(s.probability_delta * 100).toFixed(1)}%
                </p>
                <p>{s.outcome_explanation}</p>
              </article>
            ))}
          </section>
        )}

        {viewMode === "terminal" && activeTab === "history" && (
          <section aria-labelledby="hist-heading">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.5rem", marginBottom: "0.75rem" }}>
              <h2 id="hist-heading" style={{ margin: 0 }}>Research Run History</h2>
              {history.length > 0 && (
                <button type="button" className="btn btn-secondary" onClick={() => void handleClearResearchHistory()}>
                  Clear History
                </button>
              )}
            </div>
            <div className="card">
              <table>
                <thead>
                  <tr>
                    <th>Run ID</th>
                    <th>Ticker</th>
                    <th>Horizon</th>
                    <th>Direction</th>
                    <th>Probability</th>
                    <th>Data Status</th>
                    <th>Duration</th>
                  </tr>
                </thead>
                <tbody>
                  {initialLoading ? (
                    Array.from({ length: 4 }).map((_, idx) => (
                      <tr key={idx} aria-hidden="true">
                        <td colSpan={7}><div className="skeleton skeleton-line" style={{ marginBottom: 0 }} /></td>
                      </tr>
                    ))
                  ) : (
                    history.map((h) => (
                      <tr key={h.run_id}>
                        <td><code>{h.run_id}</code></td>
                        <td>{h.ticker}</td>
                        <td>{h.horizon}</td>
                        <td>{h.direction}</td>
                        <td>{Math.round(h.probability * 100)}%</td>
                        <td>{h.data_status}</td>
                        <td>{h.total_duration_ms} ms</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {viewMode === "terminal" && activeTab === "sources" && (
          <section aria-labelledby="src-heading">
            <h2 id="src-heading">Data-Source Health & Freshness Status</h2>
            <div className="card">
              <table>
                <thead>
                  <tr>
                    <th>Source</th>
                    <th>Type</th>
                    <th>Status</th>
                    <th>Healthy</th>
                    <th>Latency</th>
                    <th>Notes</th>
                  </tr>
                </thead>
                <tbody>
                  {initialLoading ? (
                    Array.from({ length: 4 }).map((_, idx) => (
                      <tr key={idx} aria-hidden="true">
                        <td colSpan={6}><div className="skeleton skeleton-line" style={{ marginBottom: 0 }} /></td>
                      </tr>
                    ))
                  ) : (
                    sources.map((s) => (
                      <tr key={s.source_id}>
                        <td><strong>{s.name}</strong></td>
                        <td>{s.provider_type}</td>
                        <td><span className="badge badge-info">{s.status}</span></td>
                        <td>{s.healthy ? "Healthy" : "Degraded"}</td>
                        <td>{s.latency_ms} ms</td>
                        <td>{s.notes}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </section>
        )}
        </main>
      </div>

      <footer className="app-footer" role="contentinfo">
        <div className="app-footer-inner">
          <span>
            <strong>Educational Guardrail:</strong> Research for educational purposes only — not SEBI-registered investment advice. Virtual INR paper trading only.
          </span>
          <div style={{ display: "flex", gap: "0.75rem", alignItems: "center", flexWrap: "wrap" }}>
            <a href="/docs" className="footer-link">OpenAPI Docs (/docs)</a>
            <a href="/health" className="footer-link">System Health (/health)</a>
          </div>
        </div>
      </footer>

      {a11yOpen && (
        <div
          className={`modal-backdrop ${a11yClosing ? "closing" : ""}`}
          onClick={(e) => {
            if (e.target === e.currentTarget) closeA11yModal();
          }}
        >
          <div
            id="a11y-panel"
            className={`modal-panel ${a11yClosing ? "closing" : ""}`}
            role="dialog"
            aria-modal="true"
            aria-labelledby="a11y-modal-title"
            style={{ maxWidth: "560px" }}
          >
            <div className="modal-header">
              <div>
                <h2 id="a11y-modal-title" style={{ margin: 0 }}>Accessibility Settings</h2>
                <span className="muted" style={{ fontSize: "0.84rem" }}>
                  WCAG 2.2 AA display, motion &amp; readability preferences
                </span>
              </div>
              <button type="button" className="btn btn-secondary btn-icon" onClick={closeA11yModal} aria-label="Close accessibility modal">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  <line x1="18" y1="6" x2="6" y2="18" />
                  <line x1="6" y1="6" x2="18" y2="18" />
                </svg>
              </button>
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: "0.9rem" }}>
              <div className="ticker-card-head" style={{ alignItems: "center" }}>
                <div>
                  <strong>High Contrast Mode</strong>
                  <div className="muted" style={{ fontSize: "0.82rem" }}>Pure black ink, white surfaces, and 2px borders</div>
                </div>
                <button
                  type="button"
                  className={`btn ${highContrast ? "" : "btn-secondary"}`}
                  aria-pressed={highContrast}
                  onClick={() => setHighContrast((v) => !v)}
                >
                  {highContrast ? "On" : "Off"}
                </button>
              </div>

              <div className="ticker-card-head" style={{ alignItems: "center" }}>
                <div>
                  <strong>Reduced Motion</strong>
                  <div className="muted" style={{ fontSize: "0.82rem" }}>Disables modal, toast, and shimmer animations</div>
                </div>
                <button
                  type="button"
                  className={`btn ${reducedMotion ? "" : "btn-secondary"}`}
                  aria-pressed={reducedMotion}
                  onClick={() => setReducedMotion((v) => !v)}
                >
                  {reducedMotion ? "On" : "Off"}
                </button>
              </div>

              <div className="ticker-card-head" style={{ alignItems: "center" }}>
                <div>
                  <strong>Wide Text Spacing</strong>
                  <div className="muted" style={{ fontSize: "0.82rem" }}>Increases letter, word, and line spacing</div>
                </div>
                <button
                  type="button"
                  className={`btn ${wideSpacing ? "" : "btn-secondary"}`}
                  aria-pressed={wideSpacing}
                  onClick={() => setWideSpacing((v) => !v)}
                >
                  {wideSpacing ? "On" : "Off"}
                </button>
              </div>

              <div className="ticker-card-head" style={{ alignItems: "center" }}>
                <div>
                  <label htmlFor="a11y-font-size" style={{ margin: 0, color: "var(--text)" }}>Text Size Scale</label>
                  <div className="muted" style={{ fontSize: "0.82rem" }}>Adjusts base typography across all screens</div>
                </div>
                <select
                  id="a11y-font-size"
                  value={fontScale}
                  onChange={(e) => setFontScale(e.target.value as "16px" | "18px" | "20px")}
                  style={{ width: "auto", minWidth: "160px" }}
                >
                  <option value="16px">Default (16px)</option>
                  <option value="18px">Large (18px)</option>
                  <option value="20px">Extra Large (20px)</option>
                </select>
              </div>
            </div>

            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: "1.35rem", paddingTop: "0.9rem", borderTop: "1px solid var(--border)", gap: "0.5rem", flexWrap: "wrap" }}>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => {
                  setHighContrast(false);
                  setReducedMotion(false);
                  setWideSpacing(false);
                  setFontScale("16px");
                  pushToast("Accessibility settings reset to defaults", "info");
                }}
              >
                Reset Defaults
              </button>
              <button type="button" className="btn" onClick={closeA11yModal}>
                Done
              </button>
            </div>
          </div>
        </div>
      )}

      {modalOpen && modalRun && (
        <div
          className={`modal-backdrop ${modalClosing ? "closing" : ""}`}
          onClick={(e) => {
            if (e.target === e.currentTarget) closeModal();
          }}
        >
          <div
            className={`modal-panel ${modalClosing ? "closing" : ""}`}
            role="dialog"
            aria-modal="true"
            aria-labelledby="modal-title"
          >
            <div className="modal-header">
              <div>
                <h2 id="modal-title" style={{ margin: 0 }}>
                  {modalRun.ticker} — Instant Research Brief
                </h2>
                <span className="muted" style={{ fontSize: "0.84rem" }}>
                  {modalRun.company.name} · {modalRun.total_duration_ms} ms
                </span>
              </div>
              <button type="button" className="btn btn-secondary btn-icon" onClick={closeModal} aria-label="Close modal">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  <line x1="18" y1="6" x2="6" y2="18" />
                  <line x1="6" y1="6" x2="18" y2="18" />
                </svg>
              </button>
            </div>

            <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", marginBottom: "0.9rem" }}>
              <span className={`badge ${modalRun.forecast.direction === "UP" ? "badge-up" : modalRun.forecast.direction === "DOWN" ? "badge-down" : "badge-warn"}`}>
                Forecast: {modalRun.forecast.direction} ({Math.round(modalRun.forecast.probability * 100)}%)
              </span>
              <span className="badge badge-info">Horizon: {modalRun.forecast.horizon}</span>
              <span className="badge badge-info">Risk: {modalRun.risk_assessment.risk_level}</span>
            </div>

            <p>
              <strong>Plain-English Summary ({LANGUAGES.find((l) => l.code === explainLang)?.label}):</strong>{" "}
              {formatRegionalSummary(modalRun, explainLang)}
            </p>
            <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", alignItems: "center", marginBottom: "0.75rem" }}>
              <label htmlFor="modal-lang-select" className="sr-only">Brief Language</label>
              <select
                id="modal-lang-select"
                aria-label="Brief Language"
                value={explainLang}
                onChange={(e) => setExplainLang(e.target.value as LangCode)}
                style={{ width: "auto", minWidth: "180px" }}
              >
                {LANGUAGES.map((l) => (
                  <option key={l.code} value={l.code}>{l.label}</option>
                ))}
              </select>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => speakSummary(formatRegionalSummary(modalRun, explainLang))}
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
                  <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
                  <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
                </svg>
                <span>Listen</span>
              </button>
            </div>
            <p className="muted" style={{ fontSize: "0.88rem" }}>
              <strong>Risk Guardrail:</strong> {modalRun.risk_assessment.rationale}
            </p>
            <p className="muted" style={{ fontSize: "0.82rem" }}>
              <strong>Top Citations:</strong>{" "}
              {modalRun.forecast.supporting_evidence.map((c) => c.passage_id).join(", ") || "None"}
            </p>

            <div style={{ display: "flex", gap: "0.6rem", justifyContent: "flex-end", marginTop: "1.25rem", flexWrap: "wrap" }}>
              <button type="button" className="btn btn-secondary" onClick={closeModal}>
                Stay on Homepage
              </button>
              <button
                type="button"
                className="btn"
                onClick={() => {
                  closeModal();
                  navigateTo("terminal", "debate");
                }}
              >
                Inspect Full 10-Agent Debate →
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="toast-stack" aria-live="polite" aria-label="Notifications">
        {toasts.map((t) => (
          <div key={t.id} className={`toast toast-${t.kind}`} role="status">
            <span>{t.text}</span>
            <button
              type="button"
              className="toast-close"
              aria-label="Dismiss notification"
              onClick={() => setToasts((prev) => prev.filter((x) => x.id !== t.id))}
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
