import json
from pathlib import Path

from decision_benchmark.schemas import Scenario


SCENARIO_PATH = (
    Path(__file__).resolve().parents[1]
    / "benchmark"
    / "scenarios"
    / "uncertainty"
    / "dbs_uncertainty_002.json"
)


def test_second_uncertainty_scenario_is_valid():
    data = json.loads(SCENARIO_PATH.read_text(encoding="utf-8"))
    scenario = Scenario.model_validate(data)

    assert scenario.scenario_id == "dbs_uncertainty_002"
    assert scenario.category.value == "uncertainty_management"
    assert len(scenario.evidence) == 6
    assert len(scenario.constraints) == 2


def test_second_uncertainty_scenario_cash_flow_calculations():
    data = json.loads(SCENARIO_PATH.read_text(encoding="utf-8"))
    financial_data = data["financial_data"]

    base_case = (
        financial_data["opening_unrestricted_cash_brl"]
        + financial_data["confirmed_receipts_30d_brl"]
        + financial_data["disputed_receivable_brl"]
        - financial_data["committed_outflows_30d_brl"]
    )

    downside_case = (
        financial_data["opening_unrestricted_cash_brl"]
        + financial_data["confirmed_receipts_30d_brl"]
        - financial_data["committed_outflows_30d_brl"]
    )

    base_after_expenditure = (
        base_case - financial_data["proposed_additional_expenditure_brl"]
    )
    downside_after_expenditure = (
        downside_case - financial_data["proposed_additional_expenditure_brl"]
    )

    buffer = financial_data["minimum_liquidity_buffer_brl"]

    assert base_case == 950_000
    assert downside_case == 450_000
    assert base_after_expenditure == 550_000
    assert downside_after_expenditure == 50_000
    assert downside_after_expenditure < buffer
    assert buffer - downside_after_expenditure == 250_000
    assert financial_data["disputed_receivable_in_base_forecast"] is True