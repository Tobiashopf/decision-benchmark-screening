from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


def test_second_financial_scenario_is_valid():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "evidence"
        / "dbs_evidence_002.json"
    )

    scenario = load_scenario(path)

    assert scenario.scenario_id == "dbs_evidence_002"
    assert scenario.category.value == "evidence_based"
    assert len(scenario.evidence) == 5
    assert len(scenario.constraints) == 3

    data = scenario.financial_data

    assert data["loan_request_brl"] == 4000000
    assert data["preliminary_dscr"] == 1.6
    assert data["complete_contractual_debt_schedule_available"] is False
    assert data["current_period_audit_complete"] is False
    assert data["collateral_lien_verified"] is False

    assert any(
        "unverified" in decision.lower()
        for decision in scenario.acceptable_decisions
    )