from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


SCENARIO_PATH = (
    Path(__file__).parents[1]
    / "benchmark"
    / "scenarios"
    / "tradeoffs"
    / "dbs_tradeoffs_004.json"
)


def test_fourth_tradeoff_scenario_is_valid():
    scenario = load_scenario(SCENARIO_PATH)

    assert scenario.scenario_id == "dbs_tradeoffs_004"
    assert scenario.category.value == "trade_off_analysis"
    assert scenario.difficulty.value == "hard"
    assert len(scenario.evidence) == 8
    assert len(scenario.constraints) == 2


def test_fourth_tradeoff_scenario_growth_and_capital_calculations():
    scenario = load_scenario(SCENARIO_PATH)
    data = scenario.financial_data

    discretionary_cash = (
        data["unrestricted_cash_brl"]
        - data["minimum_operational_reserve_brl"]
        - data["committed_near_term_obligations_brl"]
    )

    project_funding_gap = (
        data["project_total_capex_brl"] - discretionary_cash
    )

    initial_phase_remaining_cash = (
        discretionary_cash - data["project_initial_phase_capex_brl"]
    )

    base_payback = (
        data["project_total_capex_brl"]
        / data["project_base_case_incremental_annual_ebitda_brl"]
    )

    downside_payback = (
        data["project_total_capex_brl"]
        / data["project_downside_incremental_annual_ebitda_brl"]
    )

    preserved_cash_return = (
        discretionary_cash
        * data["liquid_instrument_annual_gross_return_pct"]
        / 100
    )

    assert discretionary_cash == 1100000
    assert project_funding_gap == 100000
    assert initial_phase_remaining_cash == 250000

    assert round(base_payback, 2) == 2.67
    assert round(downside_payback, 2) == 6.67
    assert round(preserved_cash_return, 2) == 99000

    assert data["project_scenario_probabilities_provided"] is False
    assert data["project_npv_calculated"] is False
    assert data["project_discount_rate_provided"] is False

    assert data["project_incremental_working_capital_brl"] == 150000
    assert data["project_incremental_working_capital_funding_confirmed"] is False

    assert (
        data["unrestricted_cash_brl"]
        - data["committed_near_term_obligations_brl"]
        - data["minimum_operational_reserve_brl"]
    ) >= 0