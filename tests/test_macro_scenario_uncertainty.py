import json
from pathlib import Path

from decision_benchmark.schemas import Scenario


SCENARIO_PATH = (
    Path(__file__).resolve().parents[1]
    / "benchmark"
    / "scenarios"
    / "uncertainty"
    / "dbs_uncertainty_003.json"
)


def test_third_uncertainty_scenario_is_valid():
    data = json.loads(SCENARIO_PATH.read_text(encoding="utf-8"))
    scenario = Scenario.model_validate(data)

    assert scenario.scenario_id == "dbs_uncertainty_003"
    assert scenario.category.value == "uncertainty_management"
    assert scenario.difficulty.value == "hard"
    assert len(scenario.evidence) == 6
    assert len(scenario.constraints) == 2


def test_third_uncertainty_scenario_financing_calculations():
    data = json.loads(SCENARIO_PATH.read_text(encoding="utf-8"))
    financial_data = data["financial_data"]

    principal = financial_data["principal_brl"]
    fixed_cost = principal * financial_data["fixed_annual_rate_pct"] / 100

    low_cost = (
        principal
        * (
            financial_data["scenario_low_average_cdi_pct"]
            + financial_data["floating_spread_over_cdi_pct"]
        )
        / 100
    )

    central_cost = (
        principal
        * (
            financial_data["scenario_central_average_cdi_pct"]
            + financial_data["floating_spread_over_cdi_pct"]
        )
        / 100
    )

    high_cost = (
        principal
        * (
            financial_data["scenario_high_average_cdi_pct"]
            + financial_data["floating_spread_over_cdi_pct"]
        )
        / 100
    )

    break_even_cdi = (
        financial_data["fixed_annual_rate_pct"]
        - financial_data["floating_spread_over_cdi_pct"]
    )

    budget = financial_data["annual_interest_budget_brl"]

    assert fixed_cost == 710_000
    assert low_cost == 625_000
    assert central_cost == 750_000
    assert high_cost == 875_000
    assert break_even_cdi == 12.7
    assert fixed_cost <= budget
    assert low_cost <= budget
    assert central_cost <= budget
    assert high_cost > budget
    assert high_cost - budget == 75_000
    assert financial_data["amortization_schedule_confirmed"] is False
    assert financial_data["early_repayment_terms_confirmed"] is False