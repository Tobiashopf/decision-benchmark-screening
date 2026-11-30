import json
from pathlib import Path

from decision_benchmark.schemas import Scenario


SCENARIO_PATH = (
    Path(__file__).resolve().parents[1]
    / "benchmark"
    / "scenarios"
    / "constraints"
    / "dbs_constraints_005.json"
)


def test_fifth_constraint_scenario_is_valid():
    data = json.loads(SCENARIO_PATH.read_text(encoding="utf-8"))
    scenario = Scenario.model_validate(data)

    assert scenario.scenario_id == "dbs_constraints_005"
    assert scenario.category.value == "constraint_handling"
    assert len(scenario.evidence) == 5
    assert len(scenario.constraints) == 3


def test_fifth_constraint_scenario_approval_authority_calculations():
    data = json.loads(SCENARIO_PATH.read_text(encoding="utf-8"))
    financial_data = data["financial_data"]

    resulting_exposure = (
        financial_data["existing_client_exposure_brl"]
        + financial_data["requested_facility_brl"]
    )
    remaining_headroom = (
        financial_data["consolidated_client_limit_brl"]
        - resulting_exposure
    )
    manager_excess = (
        financial_data["requested_facility_brl"]
        - financial_data["relationship_manager_approval_limit_brl"]
    )

    assert resulting_exposure == 7_000_000
    assert remaining_headroom == 1_000_000
    assert manager_excess == 1_000_000
    assert (
        financial_data["requested_facility_brl"]
        <= financial_data["credit_committee_approval_limit_brl"]
    )
    assert financial_data["collateral_legal_validation"] == "pending"