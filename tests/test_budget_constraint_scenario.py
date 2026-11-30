from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


def test_second_constraint_scenario_is_valid():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "constraints"
        / "dbs_constraints_002.json"
    )
    scenario = load_scenario(path)

    assert scenario.scenario_id == "dbs_constraints_002"
    assert scenario.category.value == "constraint_handling"
    assert len(scenario.evidence) == 5
    assert len(scenario.constraints) == 3


def test_second_constraint_scenario_budget_calculations():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "constraints"
        / "dbs_constraints_002.json"
    )
    scenario = load_scenario(path)
    data = scenario.financial_data

    remaining_budget = (
        data["approved_annual_capex_budget_brl"]
        - data["existing_committed_capex_brl"]
    )
    gross_project_cost = (
        data["equipment_purchase_price_brl"]
        + data["installation_and_integration_brl"]
        + data["implementation_contingency_brl"]
    )
    discounted_project_cost = (
        gross_project_cost - data["vendor_discount_if_approved_brl"]
    )
    gross_total = data["existing_committed_capex_brl"] + gross_project_cost
    discounted_total = (
        data["existing_committed_capex_brl"] + discounted_project_cost
    )

    assert remaining_budget == 420_000
    assert gross_project_cost == 500_000
    assert discounted_project_cost == 465_000
    assert gross_total == 1_280_000
    assert gross_total - data["approved_annual_capex_budget_brl"] == 80_000
    assert discounted_total == 1_245_000
    assert discounted_total - data["approved_annual_capex_budget_brl"] == 45_000
    assert data["unrestricted_cash_brl"] > gross_project_cost
    assert gross_total > data["approved_annual_capex_budget_brl"]
    assert discounted_total > data["approved_annual_capex_budget_brl"]