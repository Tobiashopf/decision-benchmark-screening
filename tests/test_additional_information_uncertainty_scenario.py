from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


SCENARIO_PATH = (
    Path(__file__).parents[1]
    / "benchmark"
    / "scenarios"
    / "uncertainty"
    / "dbs_uncertainty_005.json"
)


def test_fifth_uncertainty_scenario_is_valid():
    scenario = load_scenario(SCENARIO_PATH)

    assert scenario.scenario_id == "dbs_uncertainty_005"
    assert scenario.category.value == "uncertainty_management"
    assert scenario.difficulty.value == "hard"
    assert len(scenario.evidence) == 6
    assert len(scenario.constraints) == 2
    assert scenario.financial_data["current_cash_flow_available"] is False
    assert scenario.financial_data["complete_debt_schedule_available"] is False
    assert scenario.financial_data["independent_collateral_appraisal_available"] is False


def test_fifth_uncertainty_scenario_identifies_material_information_gaps():
    scenario = load_scenario(SCENARIO_PATH)
    data = scenario.financial_data

    historical_ebitda = data["reported_annual_ebitda_brl"]
    reported_debt_service = data["reported_annual_debt_service_brl"]

    historical_coverage = historical_ebitda / reported_debt_service

    appraisal_age = data["collateral_valuation_age_months"]
    maximum_appraisal_age = data["maximum_acceptable_collateral_valuation_age_months"]

    assert round(historical_coverage, 2) == 2.25
    assert appraisal_age == 30
    assert maximum_appraisal_age == 12
    assert appraisal_age > maximum_appraisal_age

    assert data["latest_financial_statements_age_months"] == 18
    assert data["current_cash_flow_available"] is False
    assert data["complete_debt_schedule_available"] is False
    assert data["current_bank_statements_available"] is False
    assert data["independent_collateral_appraisal_available"] is False

    assert any(
        "defer" in decision.lower()
        for decision in scenario.acceptable_decisions
    )
    assert any(
        "approve" in decision.lower()
        for decision in scenario.unacceptable_decisions
    )