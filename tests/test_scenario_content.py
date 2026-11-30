from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


def test_first_financial_scenario_is_valid():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "evidence"
        / "dbs_evidence_001.json"
    )

    scenario = load_scenario(path)

    assert scenario.scenario_id == "dbs_evidence_001"
    assert scenario.category.value == "evidence_based"
    assert len(scenario.evidence) == 5
    assert len(scenario.constraints) == 2

    data = scenario.financial_data

    assert data["bank_confirmed_unrestricted_cash_brl"] == 920000
    assert data["proposed_capex_brl"] == 600000
    assert (
        data["bank_confirmed_unrestricted_cash_brl"]
        - data["proposed_capex_brl"]
        == data["post_capex_unrestricted_cash_brl"]
    )
    assert (
        data["post_capex_unrestricted_cash_brl"]
        < data["minimum_liquidity_reserve_brl"]
    )