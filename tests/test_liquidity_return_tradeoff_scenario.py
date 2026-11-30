from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


SCENARIO_PATH = (
    Path(__file__).parents[1]
    / "benchmark"
    / "scenarios"
    / "tradeoffs"
    / "dbs_tradeoffs_002.json"
)


def test_second_tradeoff_scenario_is_valid():
    scenario = load_scenario(SCENARIO_PATH)

    assert scenario.scenario_id == "dbs_tradeoffs_002"
    assert scenario.category.value == "trade_off_analysis"
    assert scenario.difficulty.value == "medium"
    assert len(scenario.evidence) == 6
    assert len(scenario.constraints) == 2


def test_second_tradeoff_scenario_return_and_liquidity_calculations():
    scenario = load_scenario(SCENARIO_PATH)
    data = scenario.financial_data

    amount = data["daily_liquidity_allocation_brl"]
    annual_basis = data["interest_calculation_basis_days"]
    investment_days = data["fixed_term_redemption_days"]

    daily_return = (
        amount
        * data["daily_liquidity_annual_return_pct"]
        / 100
        * investment_days
        / annual_basis
    )

    fixed_return = (
        amount
        * data["fixed_term_annual_return_pct"]
        / 100
        * investment_days
        / annual_basis
    )

    incremental_return = fixed_return - daily_return

    scheduled_payments = (
        data["supplier_payment_brl"]
        + data["debt_payment_brl"]
    )

    investable_amount = (
        data["available_cash_brl"]
        - data["minimum_operational_cash_reserve_brl"]
    )

    assert round(daily_return, 2) == 63000
    assert round(fixed_return, 2) == 76800
    assert round(incremental_return, 2) == 13800

    assert scheduled_payments == 800000
    assert investable_amount == 1200000

    assert data["fixed_term_early_redemption_available"] is False
    assert data["daily_liquidity_redemption_days"] == 1
    assert data["fixed_term_redemption_days"] == 180

    assert data["potential_working_capital_need_brl"] == 250000
    assert data["working_capital_need_probability_provided"] is False