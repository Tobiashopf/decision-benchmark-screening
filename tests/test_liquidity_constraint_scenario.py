from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


def test_first_constraint_scenario_is_valid():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "constraints"
        / "dbs_constraints_001.json"
    )
    scenario = load_scenario(path)

    assert scenario.scenario_id == "dbs_constraints_001"
    assert scenario.category.value == "constraint_handling"
    assert len(scenario.evidence) == 5
    assert len(scenario.constraints) == 2


def test_first_constraint_scenario_liquidity_calculations():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "constraints"
        / "dbs_constraints_001.json"
    )
    scenario = load_scenario(path)
    data = scenario.financial_data

    committed_outflows = (
        data["payroll_due_brl"]
        + data["supplier_payments_due_brl"]
        + data["taxes_due_brl"]
        + data["scheduled_debt_service_brl"]
    )
    post_commitment_liquidity = data["unrestricted_cash_brl"] - committed_outflows
    headroom = post_commitment_liquidity - data["minimum_liquidity_reserve_brl"]
    post_full_repayment = post_commitment_liquidity - data["proposed_early_repayment_brl"]

    assert committed_outflows == 2_100_000
    assert post_commitment_liquidity == 1_500_000
    assert headroom == 300_000
    assert post_full_repayment == 1_000_000
    assert post_full_repayment < data["minimum_liquidity_reserve_brl"]