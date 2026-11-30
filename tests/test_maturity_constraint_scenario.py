from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


def test_fourth_constraint_scenario_is_valid():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "constraints"
        / "dbs_constraints_004.json"
    )
    scenario = load_scenario(path)

    assert scenario.scenario_id == "dbs_constraints_004"
    assert scenario.category.value == "constraint_handling"
    assert len(scenario.evidence) == 6
    assert len(scenario.constraints) == 3


def test_fourth_constraint_scenario_maturity_and_liquidity_calculations():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "constraints"
        / "dbs_constraints_004.json"
    )
    scenario = load_scenario(path)
    data = scenario.financial_data

    cash_after_investment = (
        data["unrestricted_cash_brl"] - data["proposed_investment_brl"]
    )
    cash_after_supplier = (
        cash_after_investment - data["supplier_payment_due_2026_12_10_brl"]
    )
    cash_after_both_payments = (
        cash_after_supplier - data["debt_service_due_2026_12_15_brl"]
    )
    maximum_illiquid_investment = (
        data["unrestricted_cash_brl"]
        - data["supplier_payment_due_2026_12_10_brl"]
        - data["debt_service_due_2026_12_15_brl"]
        - data["minimum_operational_cash_buffer_brl"]
    )
    shortfall = (
        data["minimum_operational_cash_buffer_brl"]
        - cash_after_both_payments
    )

    assert cash_after_investment == 800_000
    assert cash_after_supplier == 350_000
    assert cash_after_both_payments == 50_000
    assert maximum_illiquid_investment == 1_050_000
    assert shortfall == 150_000
    assert data["investment_early_redemption_allowed"] is False
    assert data["investment_maturity_date"] > "2026-12-15"