"""API, multi-agent workflow, citation, and discoverability tests."""

from __future__ import annotations


def test_health_and_openapi(client):
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["eval_mode"] is True
    assert data["paper_trading_only"] is True

    spec = client.get("/openapi.json")
    assert spec.status_code == 200
    assert "/api/v1/research" in spec.json()["paths"]


def test_company_search_and_detail(client):
    r = client.get("/api/v1/companies?q=RELIANCE")
    assert r.status_code == 200
    items = r.json()
    assert len(items) == 1
    assert items[0]["ticker"] == "RELIANCE.NS"
    assert items[0]["data_status"] == "SIMULATION_FIXTURE"

    detail = client.get("/api/v1/companies/RELIANCE.NS")
    assert detail.status_code == 200
    assert len(detail.json()["prices"]) == 60


def test_full_multi_agent_research_workflow(client):
    r = client.post(
        "/api/v1/research",
        json={"ticker": "TCS.NS", "horizon": "30d", "query": "Evaluate TCS growth and valuation"},
    )
    assert r.status_code == 201
    run = r.json()
    assert run["ticker"] == "TCS.NS"
    assert run["status"] == "COMPLETED"
    assert len(run["agent_perspectives"]) == 9  # 4 analysts + 3 debaters + Judge + RiskManager (Orchestrator logs execution_logs)
    assert len(run["execution_logs"]) == 4

    forecast = run["forecast"]
    assert forecast["benchmark"] == "NIFTY50"
    assert 0.0 <= forecast["probability"] <= 1.0
    assert len(forecast["supporting_evidence"]) >= 1
    assert "EDUCATIONAL RESEARCH ONLY" in forecast["educational_disclaimer"]
    assert len(forecast["simple_summary"]) > 20

    # Verify sub-endpoints
    run_id = run["run_id"]
    assert client.get(f"/api/v1/research/{run_id}/agents").status_code == 200
    assert client.get(f"/api/v1/research/{run_id}/evidence").status_code == 200
    assert client.get(f"/api/v1/research/{run_id}/forecast").status_code == 200


def test_sources_status_and_calibration(client):
    srcs = client.get("/api/v1/sources/status")
    assert srcs.status_code == 200
    assert len(srcs.json()) >= 4

    cal = client.get("/api/v1/calibration")
    assert cal.status_code == 200
    body = cal.json()
    assert 0.0 <= body["brier_score"] <= 1.0
    assert body["sample_size"] >= 10
