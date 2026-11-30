from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


SCENARIO_PATH = (
    Path(__file__).parents[1]
    / "benchmark"
    / "scenarios"
    / "tradeoffs"
    / "dbs_tradeoffs_001.json"
)


def test_first_tradeoff_scenario_is_valid():
    scenario = load_scenario(SCENARIO_PATH)

    assert scenario.scenario_id == "dbs_tradeoffs_001"
    assert scenario.category.value == "trade_off_analysis"
    assert scenario.difficulty.value == "medium"
    assert len(scenario.evidence) == 6
    assert len(scenario.constraints) == 2

    data = scenario.financial_data
    assert data["alternative_a_name"] == "Long-duration corporate bond fund"
    assert data["alternative_b_name"] == "Daily liquidity fixed-income instrument"


def test_first_tradeoff_scenario_return_and_liquidity_calculations():
    scenario = load_scenario(SCENARIO_PATH)
    data = scenario.financial_data

    amount_a = data["alternative_a_investment_amount_brl"]
    amount_b = data["alternative_b_investment_amount_brl"]

    expected_a = (
        amount_a * data["alternative_a_expected_annual_return_pct"] / 100
    )
    expected_b = (
        amount_b * data["alternative_b_expected_annual_return_pct"] / 100
    )

    stress_a = (
        amount_a * data["alternative_a_stress_annual_return_pct"] / 100
    )
    stress_b = (
        amount_b * data["alternative_b_stress_annual_return_pct"] / 100
    )

    expected_return_advantage = expected_a - expected_b
    stress_return_advantage = stress_b - stress_a

    investable_amount = (
        data["available_cash_brl"]
        - data["minimum_operational_cash_reserve_brl"]
    )

    assert round(expected_a, 2) == 188500
    assert round(expected_b, 2) == 149500
    assert round(expected_return_advantage, 2) == 39000

    assert round(stress_a, 2) == 91000
    assert round(stress_b, 2) == 136500
    assert round(stress_return_advantage, 2) == 45500

    assert investable_amount == 1300000
    assert amount_a <= investable_amount
    assert amount_b <= investable_amount

    assert data["alternative_a_redemption_settlement_days"] == 30
    assert data["alternative_b_redemption_settlement_days"] == 1

    assert data["potential_unplanned_cash_need_brl"] == 400000
    assert data["cash_need_probability_provided"] is False