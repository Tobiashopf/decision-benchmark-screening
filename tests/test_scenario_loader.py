import json

import pytest

from decision_benchmark.scenario_loader import (
    load_scenario,
    load_scenarios,
)


def valid_scenario_data(scenario_id="dbs_evidence_001"):
    dimensions = [
        "evidence_quality",
        "decision_quality",
        "constraint_compliance",
        "uncertainty_management",
        "trade_off_analysis",
    ]

    rubric = {
        dimension: {
            "description": f"Evaluation of {dimension}",
            "anchors": {
                "0": "No valid evidence or reasoning.",
                "1": "Very weak performance.",
                "2": "Partially adequate performance.",
                "3": "Strong performance with minor issues.",
                "4": "Excellent and fully justified performance.",
            },
        }
        for dimension in dimensions
    }

    return {
        "scenario_id": scenario_id,
        "category": "evidence_based",
        "difficulty": "medium",
        "context": (
            "A company is evaluating its financial position "
            "before making an investment decision."
        ),
        "financial_data": {
            "cash_balance": 500000,
            "monthly_burn": 80000,
            "currency": "BRL",
        },
        "evidence": [
            {
                "evidence_id": "ev_001",
                "source": "Audited financial statement",
                "description": "The latest audited cash balance.",
                "reliability": "high",
            }
        ],
        "constraints": [],
        "task": "Assess the evidence and recommend a decision.",
        "acceptable_decisions": [
            "Proceed only if liquidity is preserved."
        ],
        "unacceptable_decisions": [
            "Allocate all cash without considering liquidity."
        ],
        "critical_failures": [
            "Ignore a mandatory liquidity requirement."
        ],
        "rubric": rubric,
        "reference_notes": [
            "The audited statement is the most reliable source."
        ],
    }


def write_scenario(directory, scenario_id="dbs_evidence_001"):
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{scenario_id}.json"
    path.write_text(
        json.dumps(valid_scenario_data(scenario_id), indent=2),
        encoding="utf-8",
    )
    return path


def test_load_valid_scenario(tmp_path):
    path = write_scenario(tmp_path)

    scenario = load_scenario(path)

    assert scenario.scenario_id == "dbs_evidence_001"


def test_load_scenarios_recursively(tmp_path):
    write_scenario(tmp_path / "evidence")
    write_scenario(tmp_path / "constraints", "dbs_constraint_001")

    scenarios = load_scenarios(tmp_path)

    assert len(scenarios) == 2
    assert {
        scenario.scenario_id for scenario in scenarios
    } == {
        "dbs_evidence_001",
        "dbs_constraint_001",
    }


def test_duplicate_scenario_ids_are_rejected(tmp_path):
    write_scenario(tmp_path / "evidence")
    write_scenario(tmp_path / "constraints")

    with pytest.raises(ValueError, match="Duplicate scenario IDs"):
        load_scenarios(tmp_path)


def test_invalid_json_is_rejected(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSON"):
        load_scenario(path)


def test_invalid_scenario_schema_is_rejected(tmp_path):
    path = tmp_path / "invalid_schema.json"
    path.write_text(
        json.dumps({"scenario_id": "invalid"}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Scenario validation failed"):
        load_scenario(path)


def test_empty_directory_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="No JSON scenario files"):
        load_scenarios(tmp_path)


def test_missing_file_is_rejected(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_scenario(tmp_path / "missing.json")


def test_missing_directory_is_rejected(tmp_path):
    with pytest.raises(NotADirectoryError):
        load_scenarios(tmp_path / "missing")