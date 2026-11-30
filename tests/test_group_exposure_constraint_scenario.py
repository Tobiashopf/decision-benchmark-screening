from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


def test_third_constraint_scenario_is_valid():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "constraints"
        / "dbs_constraints_003.json"
    )
    scenario = load_scenario(path)

    assert scenario.scenario_id == "dbs_constraints_003"
    assert scenario.category.value == "constraint_handling"
    assert len(scenario.evidence) == 5
    assert len(scenario.constraints) == 3


def test_third_constraint_scenario_group_exposure_calculations():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "constraints"
        / "dbs_constraints_003.json"
    )
    scenario = load_scenario(path)
    data = scenario.financial_data

    current_exposure = (
        data["existing_direct_exposure_brl"]
        + data["existing_affiliate_exposure_brl"]
    )
    headroom = data["group_credit_limit_brl"] - current_exposure
    exposure_after_proposal = (
        current_exposure + data["proposed_new_credit_facility_brl"]
    )
    excess = exposure_after_proposal - data["group_credit_limit_brl"]

    assert current_exposure == 25_000_000
    assert headroom == 5_000_000
    assert exposure_after_proposal == 33_000_000
    assert excess == 3_000_000
    assert data["guarantee_legally_executed"] is False
    assert data["guarantee_independently_validated"] is False