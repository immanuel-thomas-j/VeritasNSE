"""Virtual INR paper portfolio engine with deterministic risk, concentration, and stress testing."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from app.agents.analysts import compute_technical_indicators
from app.db.database import db_session, log_audit_event
from app.providers.market_data import market_provider
from app.schemas import (
    HoldingItem,
    PaperTradeRequest,
    PortfolioCreateRequest,
    PortfolioState,
    RiskAnalyticsResult,
    StressScenarioResult,
    TransactionItem,
)

MAX_SINGLE_STOCK_WEIGHT_PCT = 25.0
MAX_SECTOR_WEIGHT_PCT = 45.0


class PaperPortfolioEngine:
    """Manages virtual-only INR paper portfolios (zero real brokerage execution)."""

    def create_portfolio(self, req: PortfolioCreateRequest) -> PortfolioState:
        pid = f"pf-{uuid.uuid4().hex[:10]}"
        now = datetime.now(UTC).isoformat()
        with db_session() as conn:
            conn.execute(
                "INSERT INTO portfolios (portfolio_id, name, cash_inr, realised_pnl_inr, created_at) VALUES (?, ?, ?, 0.0, ?)",
                (pid, req.name, round(req.initial_cash_inr, 2), now),
            )
        log_audit_event("PORTFOLIO_CREATED", "PaperPortfolioEngine", "INFO", {"portfolio_id": pid, "cash_inr": req.initial_cash_inr})
        return self.get_portfolio(pid)

    def list_portfolios(self) -> list[PortfolioState]:
        with db_session() as conn:
            rows = conn.execute("SELECT portfolio_id FROM portfolios ORDER BY created_at DESC").fetchall()
        return [self.get_portfolio(r["portfolio_id"]) for r in rows]

    def execute_paper_trade(self, portfolio_id: str, req: PaperTradeRequest) -> PortfolioState:
        norm_ticker = market_provider.normalize_ticker(req.ticker)
        company = market_provider.get_company(norm_ticker)
        price = company.current_price_inr
        total = round(price * req.quantity, 2)
        now = datetime.now(UTC).isoformat()

        with db_session() as conn:
            pf = conn.execute("SELECT * FROM portfolios WHERE portfolio_id = ?", (portfolio_id,)).fetchone()
            if not pf:
                raise KeyError(f"Portfolio '{portfolio_id}' not found.")

            cash = float(pf["cash_inr"])
            realised = float(pf["realised_pnl_inr"])
            holding = conn.execute(
                "SELECT * FROM holdings WHERE portfolio_id = ? AND ticker = ?",
                (portfolio_id, norm_ticker),
            ).fetchone()

            if req.side == "BUY":
                if total > cash:
                    raise ValueError(f"Insufficient virtual cash: need ₹{total:,.2f}, available ₹{cash:,.2f}.")
                new_cash = round(cash - total, 2)
                if holding:
                    old_qty = int(holding["quantity"])
                    old_avg = float(holding["avg_entry_price_inr"])
                    new_qty = old_qty + req.quantity
                    new_avg = round(((old_qty * old_avg) + total) / new_qty, 2)
                    conn.execute(
                        "UPDATE holdings SET quantity = ?, avg_entry_price_inr = ? WHERE portfolio_id = ? AND ticker = ?",
                        (new_qty, new_avg, portfolio_id, norm_ticker),
                    )
                else:
                    conn.execute(
                        "INSERT INTO holdings (portfolio_id, ticker, quantity, avg_entry_price_inr) VALUES (?, ?, ?, ?)",
                        (portfolio_id, norm_ticker, req.quantity, price),
                    )
                conn.execute("UPDATE portfolios SET cash_inr = ? WHERE portfolio_id = ?", (new_cash, portfolio_id))
            else:  # SELL
                if not holding or int(holding["quantity"]) < req.quantity:
                    avail = int(holding["quantity"]) if holding else 0
                    raise ValueError(f"Insufficient paper shares of {norm_ticker}: requested {req.quantity}, held {avail}.")
                old_qty = int(holding["quantity"])
                old_avg = float(holding["avg_entry_price_inr"])
                pnl = round((price - old_avg) * req.quantity, 2)
                new_realised = round(realised + pnl, 2)
                new_cash = round(cash + total, 2)
                rem_qty = old_qty - req.quantity
                if rem_qty == 0:
                    conn.execute("DELETE FROM holdings WHERE portfolio_id = ? AND ticker = ?", (portfolio_id, norm_ticker))
                else:
                    conn.execute(
                        "UPDATE holdings SET quantity = ? WHERE portfolio_id = ? AND ticker = ?",
                        (rem_qty, portfolio_id, norm_ticker),
                    )
                conn.execute(
                    "UPDATE portfolios SET cash_inr = ?, realised_pnl_inr = ? WHERE portfolio_id = ?",
                    (new_cash, new_realised, portfolio_id),
                )

            tx_id = f"tx-{uuid.uuid4().hex[:10]}"
            conn.execute(
                """
                INSERT INTO transactions (tx_id, portfolio_id, ticker, side, quantity, price_inr, total_inr, rationale, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (tx_id, portfolio_id, norm_ticker, req.side, req.quantity, price, total, req.rationale, now),
            )

        log_audit_event(
            "PAPER_TRADE_EXECUTED",
            "PaperPortfolioEngine",
            "INFO",
            {"portfolio_id": portfolio_id, "side": req.side, "quantity": req.quantity, "price_inr": price},
            ticker=norm_ticker,
        )
        return self.get_portfolio(portfolio_id)

    def reset_portfolio(self, portfolio_id: str, cash_inr: float = 1000000.0) -> PortfolioState:
        """Clear holdings and transactions for a virtual paper portfolio and reset cash."""
        with db_session() as conn:
            pf = conn.execute("SELECT * FROM portfolios WHERE portfolio_id = ?", (portfolio_id,)).fetchone()
            if not pf:
                raise KeyError(f"Portfolio '{portfolio_id}' not found.")
            conn.execute("DELETE FROM holdings WHERE portfolio_id = ?", (portfolio_id,))
            conn.execute("DELETE FROM transactions WHERE portfolio_id = ?", (portfolio_id,))
            conn.execute(
                "UPDATE portfolios SET cash_inr = ?, realised_pnl_inr = 0.0 WHERE portfolio_id = ?",
                (round(cash_inr, 2), portfolio_id),
            )
        log_audit_event("PORTFOLIO_RESET", "PaperPortfolioEngine", "INFO", {"portfolio_id": portfolio_id, "cash_inr": cash_inr})
        return self.get_portfolio(portfolio_id)

    def delete_portfolio(self, portfolio_id: str) -> None:
        """Delete a virtual paper portfolio and its holdings/transactions."""
        with db_session() as conn:
            pf = conn.execute("SELECT * FROM portfolios WHERE portfolio_id = ?", (portfolio_id,)).fetchone()
            if not pf:
                raise KeyError(f"Portfolio '{portfolio_id}' not found.")
            conn.execute("DELETE FROM portfolios WHERE portfolio_id = ?", (portfolio_id,))
        log_audit_event("PORTFOLIO_DELETED", "PaperPortfolioEngine", "INFO", {"portfolio_id": portfolio_id})

    def get_portfolio(self, portfolio_id: str) -> PortfolioState:
        with db_session() as conn:
            pf = conn.execute("SELECT * FROM portfolios WHERE portfolio_id = ?", (portfolio_id,)).fetchone()
            if not pf:
                raise KeyError(f"Portfolio '{portfolio_id}' not found.")
            h_rows = conn.execute("SELECT * FROM holdings WHERE portfolio_id = ?", (portfolio_id,)).fetchall()
            tx_rows = conn.execute(
                "SELECT * FROM transactions WHERE portfolio_id = ? ORDER BY timestamp DESC LIMIT 50",
                (portfolio_id,),
            ).fetchall()

        cash = float(pf["cash_inr"])
        realised = float(pf["realised_pnl_inr"])

        raw_holdings = []
        invested_val = 0.0
        unrealised_total = 0.0
        for h in h_rows:
            comp = market_provider.get_company(h["ticker"])
            qty = int(h["quantity"])
            avg_p = float(h["avg_entry_price_inr"])
            curr_p = comp.current_price_inr
            mkt_val = round(qty * curr_p, 2)
            u_pnl = round((curr_p - avg_p) * qty, 2)
            u_pct = round(((curr_p - avg_p) / avg_p) * 100.0, 2) if avg_p > 0 else 0.0
            invested_val += mkt_val
            unrealised_total += u_pnl
            raw_holdings.append((h, comp, mkt_val, u_pnl, u_pct))

        total_val = round(cash + invested_val, 2)
        holdings: list[HoldingItem] = []
        for h, comp, mkt_val, u_pnl, u_pct in raw_holdings:
            weight = round((mkt_val / total_val) * 100.0, 2) if total_val > 0 else 0.0
            holdings.append(
                HoldingItem(
                    ticker=h["ticker"],
                    name=comp.name,
                    sector=comp.sector,
                    quantity=int(h["quantity"]),
                    avg_entry_price_inr=float(h["avg_entry_price_inr"]),
                    current_price_inr=comp.current_price_inr,
                    market_value_inr=mkt_val,
                    unrealised_pnl_inr=u_pnl,
                    unrealised_pnl_pct=u_pct,
                    weight_pct=weight,
                )
            )

        transactions = [
            TransactionItem(
                tx_id=t["tx_id"],
                ticker=t["ticker"],
                side=t["side"],
                quantity=int(t["quantity"]),
                price_inr=float(t["price_inr"]),
                total_inr=float(t["total_inr"]),
                timestamp=t["timestamp"],
                rationale=t["rationale"],
            )
            for t in tx_rows
        ]

        risk = self._compute_risk(portfolio_id, total_val, cash, invested_val, holdings)
        return PortfolioState(
            portfolio_id=portfolio_id,
            name=pf["name"],
            created_at=pf["created_at"],
            cash_inr=round(cash, 2),
            invested_value_inr=round(invested_val, 2),
            total_value_inr=total_val,
            realised_pnl_inr=round(realised, 2),
            unrealised_pnl_inr=round(unrealised_total, 2),
            holdings=holdings,
            transactions=transactions,
            risk_analytics=risk,
        )

    def _compute_risk(
        self,
        portfolio_id: str,
        total_val: float,
        cash: float,
        invested_val: float,
        holdings: list[HoldingItem],
    ) -> RiskAnalyticsResult:
        cash_pct = round((cash / total_val) * 100.0, 2) if total_val > 0 else 100.0
        invested_pct = round((invested_val / total_val) * 100.0, 2) if total_val > 0 else 0.0

        sector_exp: dict[str, float] = {}
        for h in holdings:
            sector_exp[h.sector] = round(sector_exp.get(h.sector, 0.0) + h.weight_pct, 2)

        hhi = round(sum((h.weight_pct / 100.0) ** 2 for h in holdings), 4)
        max_pos = max((h.weight_pct for h in holdings), default=0.0)

        breaches: list[str] = []
        for h in holdings:
            if h.weight_pct > MAX_SINGLE_STOCK_WEIGHT_PCT:
                breaches.append(f"{h.ticker} weight {h.weight_pct}% exceeds {MAX_SINGLE_STOCK_WEIGHT_PCT}% limit.")
        for sec, w in sector_exp.items():
            if w > MAX_SECTOR_WEIGHT_PCT:
                breaches.append(f"Sector '{sec}' exposure {w}% exceeds {MAX_SECTOR_WEIGHT_PCT}% limit.")

        weighted_vol = 0.0
        weighted_dd = 0.0
        for h in holdings:
            prices, _ = market_provider.get_price_history(h.ticker, days=60)
            ind = compute_technical_indicators([p.close for p in prices])
            w = h.weight_pct / 100.0
            weighted_vol += w * ind["volatility_ann_pct"]
            weighted_dd += w * ind["max_drawdown_pct"]

        stress_tests = [
            StressScenarioResult(
                scenario_name="NIFTY50 -10% Broad Market Crash",
                description="Simulates a 10% equity market sell-off across all invested holdings.",
                estimated_portfolio_impact_pct=round(-0.10 * invested_pct, 2),
                estimated_portfolio_impact_inr=round(-0.10 * invested_val, 2),
            ),
            StressScenarioResult(
                scenario_name="RBI +100 bps Surprise Rate Hike",
                description="Higher impact (-12%) on Banking/Auto, moderate (-5%) on Energy/IT.",
                estimated_portfolio_impact_pct=round(
                    sum(
                        -(0.12 if h.sector in {"Banking & Financial Services", "Automobile"} else 0.05) * h.weight_pct
                        for h in holdings
                    ),
                    2,
                ),
                estimated_portfolio_impact_inr=round(
                    sum(
                        -(0.12 if h.sector in {"Banking & Financial Services", "Automobile"} else 0.05) * h.market_value_inr
                        for h in holdings
                    ),
                    2,
                ),
            ),
        ]

        return RiskAnalyticsResult(
            portfolio_id=portfolio_id,
            total_value_inr=total_val,
            cash_pct=cash_pct,
            invested_pct=invested_pct,
            sector_exposure=sector_exp,
            hhi_concentration=hhi,
            max_single_position_pct=max_pos,
            position_limit_breaches=breaches,
            portfolio_volatility_annualized_pct=round(weighted_vol, 2),
            max_drawdown_pct=round(weighted_dd, 2),
            stress_tests=stress_tests,
        )


portfolio_engine = PaperPortfolioEngine()
