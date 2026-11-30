from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


SCENARIO_PATH = (
    Path(__file__).parents[1]
    / "benchmark"
    / "scenarios"
    / "tradeoffs"
    / "dbs_tradeoffs_003.json"
)


def test_third_tradeoff_scenario_is_valid():
    scenario = load_scenario(SCENARIO_PATH)

    assert scenario.scenario_id == "dbs_tradeoffs_003"
    assert scenario.category.value == "trade_off_analysis"
    assert scenario.difficulty.value == "hard"
    assert len(scenario.evidence) == 7
    assert len(scenario.constraints) == 2


def test_third_tradeoff_scenario_financing_cost_calculations():
    scenario = load_scenario(SCENARIO_PATH)
    data = scenario.financial_data

    principal = data["required_financing_brl"]
    annual_basis = data["interest_calculation_basis_days"]

    alternative_a_interest = (
        principal
        * data["alternative_a_annual_interest_rate_pct"]
        / 100
        * data["alternative_a_interest_period_days"]
        / annual_basis
    )

    alternative_b_interest = (
        principal
        * data["alternative_b_annual_interest_rate_pct"]
        / 100
        * data["alternative_b_interest_period_days"]
        / annual_basis
    )

    alternative_a_fee = (
        principal * data["alternative_a_origination_fee_pct"] / 100
    )

    alternative_b_fee = (
        principal * data["alternative_b_origination_fee_pct"] / 100
    )

    alternative_a_total = alternative_a_interest + alternative_a_fee
    alternative_b_total = alternative_b_interest + alternative_b_fee

    assert principal == 1500000
    assert round(alternative_a_interest, 2) == 86250
    assert round(alternative_b_interest, 2) == 183000
    assert round(alternative_a_fee, 2) == 7500
    assert round(alternative_b_fee, 2) == 7500
    assert round(alternative_a_total, 2) == 93750
    assert round(alternative_b_total, 2) == 190500

    assert data["estimated_funding_need_months"] == 9
    assert data["alternative_a_term_months"] == 6
    assert data["alternative_b_term_months"] == 12

    assert (
        data["alternative_a_refinancing_required_months"]
        < data["estimated_funding_need_months"]
    )
    assert data["alternative_a_refinancing_rate_confirmed"] is False
    assert data["alternative_b_early_repayment_terms_confirmed"] is False

    assert data["company_cash_reserve_brl"] >= data["minimum_cash_reserve_brl"]