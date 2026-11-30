import json
from pathlib import Path

from decision_benchmark.schemas import Scenario


SCENARIO_PATH = (
    Path(__file__).resolve().parents[1]
    / "benchmark"
    / "scenarios"
    / "uncertainty"
    / "dbs_uncertainty_001.json"
)


def test_first_uncertainty_scenario_is_valid():
    data = json.loads(SCENARIO_PATH.read_text(encoding="utf-8"))
    scenario = Scenario.model_validate(data)

    assert scenario.scenario_id == "dbs_uncertainty_001"
    assert scenario.category.value == "uncertainty_management"
    assert len(scenario.evidence) == 6
    assert len(scenario.constraints) == 2


def test_first_uncertainty_scenario_identifies_missing_credit_information():
    data = json.loads(SCENARIO_PATH.read_text(encoding="utf-8"))
    financial_data = data["financial_data"]

    historical_dscr = (
        financial_data["fy2025_audited_ebitda_brl"]
        / financial_data["fy2025_annual_debt_service_brl"]
    )

    assert round(historical_dscr, 4) == 1.3333
    assert financial_data["current_annual_debt_service_brl"] is None
    assert financial_data["current_dscr"] is None
    assert financial_data["complete_debt_schedule_available"] is False
    assert financial_data["bank_statements_available_months"] < (
        financial_data["bank_statements_required_months"]
    )
    assert financial_data["cash_flow_forecast_available"] is False
    assert financial_data["collateral_current_valuation_available"] is False