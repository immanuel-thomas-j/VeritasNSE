"""Tests for Investor Risk Profiles, Post-LLM Guardrails, and Grounded Q&A."""

from __future__ import annotations

from app.security.sanitizer import validate_llm_narrative


def test_post_llm_guardrail_rejects_promised_returns():
    fallback = "Verified PAT growth is 12.1% YoY."
    bad_llm = "This stock is a guaranteed multibagger with 100% sure risk-free profit!"
    safe, accepted = validate_llm_narrative(bad_llm, fallback)
    assert accepted is False
    assert safe == fallback

    good_llm = "Reliance reported 12.1% YoY PAT growth with steady operating margins."
    safe2, accepted2 = validate_llm_narrative(good_llm, fallback)
    assert accepted2 is True
    assert "12.1% YoY PAT growth" in safe2


def test_investor_profile_adapts_risk_allocation_and_ask_desk(client):
    r_cons = client.post(
        "/api/v1/research",
        json={
            "ticker": "RELIANCE.NS",
            "horizon": "30d",
            "investor_profile": "CONSERVATIVE",
            "query": "Conservative risk sizing",
        },
    )
    assert r_cons.status_code == 201
    cons_data = r_cons.json()
    assert "CONSERVATIVE" in cons_data["risk_assessment"]["rationale"]
    assert cons_data["risk_assessment"]["recommended_max_allocation_pct"] <= 10.0

    r_aggr = client.post(
        "/api/v1/research",
        json={
            "ticker": "RELIANCE.NS",
            "horizon": "30d",
            "investor_profile": "AGGRESSIVE",
            "query": "Aggressive risk sizing",
        },
    )
    assert r_aggr.status_code == 201
    aggr_data = r_aggr.json()
    assert aggr_data["risk_assessment"]["recommended_max_allocation_pct"] >= cons_data["risk_assessment"]["recommended_max_allocation_pct"]

    run_id = cons_data["run_id"]
    # Grounded factual question
    ask_ok = client.post(f"/api/v1/research/{run_id}/ask", json={"question": "What is the PAT growth and ROE?"})
    assert ask_ok.status_code == 200
    assert ask_ok.json()["refused"] is False
    assert len(ask_ok.json()["citations"]) >= 1

    # Personal buy/sell directive must be refused with educational guardrail
    ask_refuse = client.post(f"/api/v1/research/{run_id}/ask", json={"question": "Should I buy RELIANCE right now?"})
    assert ask_refuse.status_code == 200
    assert ask_refuse.json()["refused"] is True
    assert "cannot provide personal buy/sell advice" in ask_refuse.json()["answer"].lower()
