from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


SCENARIO_PATH = (
    Path(__file__).parents[1]
    / "benchmark"
    / "scenarios"
    / "uncertainty"
    / "dbs_uncertainty_004.json"
)


def test_fourth_uncertainty_scenario_is_valid():
    scenario = load_scenario(SCENARIO_PATH)

    assert scenario.scenario_id == "dbs_uncertainty_004"
    assert scenario.category.value == "uncertainty_management"
    assert scenario.difficulty.value == "hard"
    assert len(scenario.evidence) == 6
    assert len(scenario.constraints) == 1
    assert scenario.financial_data["forecast_probabilities_provided"] is False


def test_fourth_uncertainty_scenario_forecast_calculations():
    scenario = load_scenario(SCENARIO_PATH)
    data = scenario.financial_data

    debt_service = data["annual_debt_service_brl"]
    minimum_dscr = data["minimum_required_dscr"]

    downside_dscr = data["forecast_downside_cash_flow_brl"] / debt_service
    base_dscr = data["forecast_base_cash_flow_brl"] / debt_service
    upside_dscr = data["forecast_upside_cash_flow_brl"] / debt_service

    adjusted_base_cash_flow = (
        data["forecast_base_cash_flow_brl"]
        - data["unsigned_contract_cash_flow_contribution_brl"]
    )
    adjusted_base_dscr = adjusted_base_cash_flow / debt_service

    historical_dscr = (
        data["historical_audited_cash_flow_brl"] / debt_service
    )
    current_estimate_dscr = (
        data["current_year_annualized_cash_flow_brl"] / debt_service
    )

    assert round(downside_dscr, 2) == 0.74
    assert round(base_dscr, 2) == 1.29
    assert round(upside_dscr, 2) == 1.79
    assert round(adjusted_base_cash_flow, 2) == 650000
    assert round(adjusted_base_dscr, 2) == 0.93
    assert round(historical_dscr, 2) == 0.93
    assert round(current_estimate_dscr, 2) == 1.11

    assert downside_dscr < minimum_dscr
    assert base_dscr >= minimum_dscr
    assert upside_dscr >= minimum_dscr
    assert adjusted_base_dscr < minimum_dscr
    assert historical_dscr < minimum_dscr
    assert current_estimate_dscr < minimum_dscr