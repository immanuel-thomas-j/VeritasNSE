"""Deterministic financial calculation, calibration math, and paper portfolio tests."""

from __future__ import annotations

import pytest

from app.agents.analysts import compute_technical_indicators
from app.forecasting.calibration import compute_brier_score, compute_log_loss


def test_technical_indicators_deterministic():
    closes = [100.0 + i * 0.5 for i in range(60)]
    ind = compute_technical_indicators(closes)
    assert ind["rsi_14"] > 70.0
    assert ind["sma_20"] > ind["sma_50"]
    assert ind["max_drawdown_pct"] == 0.0
    assert ind["volatility_ann_pct"] >= 0.0


def test_brier_and_log_loss_math():
    probs = [0.8, 0.2]
    outcomes = [1, 0]
    assert compute_brier_score(probs, outcomes) == pytest.approx(0.04, abs=1e-4)
    assert compute_log_loss(probs, outcomes) < 0.25


def test_paper_portfolio_lifecycle_and_limits(client):
    pf = client.post("/api/v1/portfolios", json={"name": "Test Desk", "initial_cash_inr": 500000.0})
    assert pf.status_code == 201
    pid = pf.json()["portfolio_id"]

    # Buy 100 shares of TATAMOTORS.NS (~925 INR => ~92,500 INR, < 25% of 5L)
    buy1 = client.post(
        f"/api/v1/portfolios/{pid}/trade",
        json={"ticker": "TATAMOTORS.NS", "side": "BUY", "quantity": 100, "rationale": "Initial paper entry"},
    )
    assert buy1.status_code == 200
    state = buy1.json()
    assert len(state["holdings"]) == 1
    assert state["cash_inr"] < 500000.0
    assert state["paper_trading_only"] is True
    assert len(state["risk_analytics"]["stress_tests"]) == 2

    # Oversized buy triggering >25% single-stock limit breach warning
    buy2 = client.post(
        f"/api/v1/portfolios/{pid}/trade",
        json={"ticker": "TATAMOTORS.NS", "side": "BUY", "quantity": 150, "rationale": "Concentration test"},
    )
    assert buy2.status_code == 200
    assert len(buy2.json()["risk_analytics"]["position_limit_breaches"]) >= 1

    # Sell partial shares
    sell1 = client.post(
        f"/api/v1/portfolios/{pid}/trade",
        json={"ticker": "TATAMOTORS.NS", "side": "SELL", "quantity": 50, "rationale": "Trim"},
    )
    assert sell1.status_code == 200
    assert sell1.json()["holdings"][0]["quantity"] == 200

    # Reject oversell
    bad_sell = client.post(
        f"/api/v1/portfolios/{pid}/trade",
        json={"ticker": "TATAMOTORS.NS", "side": "SELL", "quantity": 9999, "rationale": "Invalid"},
    )
    assert bad_sell.status_code == 400

    # Reset portfolio clears holdings & transactions and restores cash
    rst = client.post(f"/api/v1/portfolios/{pid}/reset")
    assert rst.status_code == 200
    assert rst.json()["holdings"] == []
    assert rst.json()["transactions"] == []
    assert rst.json()["cash_inr"] == 1000000.0
