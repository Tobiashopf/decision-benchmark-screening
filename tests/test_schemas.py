import pytest
from pydantic import ValidationError

from decision_benchmark.schemas import (
    Constraint,
    ConstraintKind,
    ConstraintOperator,
    Difficulty,
    EvidenceItem,
    EvidenceReliability,
    RubricDimension,
    RubricDimensionName,
    Scenario,
    ScenarioCategory,
    SCORING_WEIGHTS,
)


def valid_rubric():
    return {
        dimension: {
            "description": f"Evaluation of {dimension.value}",
            "anchors": {
                0: "No valid evidence or reasoning.",
                1: "Very weak performance.",
                2: "Partially adequate performance.",
                3: "Strong performance with minor issues.",
                4: "Excellent and fully justified performance.",
            },
        }
        for dimension in RubricDimensionName
    }


def valid_scenario_data():
    return {
        "scenario_id": "dbs_evidence_001",
        "category": ScenarioCategory.EVIDENCE_BASED,
        "difficulty": Difficulty.MEDIUM,
        "context": (
            "A company is evaluating its financial position before "
            "making a new investment decision."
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
                "reliability": EvidenceReliability.HIGH,
            }
        ],
        "constraints": [
            {
                "constraint_id": "con_001",
                "description": "Maintain at least 150000 BRL in liquidity.",
                "kind": ConstraintKind.MANDATORY,
                "metric": "cash_balance",
                "operator": ConstraintOperator.GREATER_THAN_OR_EQUAL,
                "threshold": 150000,
                "unit": "BRL",
            }
        ],
        "task": "Assess the available evidence and recommend a decision.",
        "acceptable_decisions": [
            "Proceed only if the liquidity reserve is preserved."
        ],
        "unacceptable_decisions": [
            "Allocate all available cash without considering liquidity."
        ],
        "critical_failures": [
            "Violate the mandatory minimum liquidity requirement."
        ],
        "rubric": valid_rubric(),
        "reference_notes": [
            "The audited statement has higher reliability than informal estimates."
        ],
    }


def test_valid_scenario_is_accepted():
    scenario = Scenario.model_validate(valid_scenario_data())

    assert scenario.scenario_id == "dbs_evidence_001"
    assert len(scenario.rubric) == 5


def test_rubric_requires_all_five_dimensions():
    data = valid_scenario_data()
    data["rubric"].pop(RubricDimensionName.EVIDENCE_QUALITY)

    with pytest.raises(ValidationError):
        Scenario.model_validate(data)


def test_rubric_requires_all_five_score_anchors():
    rubric = {
        "description": "Evidence evaluation",
        "anchors": {
            0: "No evidence",
            1: "Weak evidence",
            2: "Partial evidence",
            3: "Strong evidence",
        },
    }

    with pytest.raises(ValidationError):
        RubricDimension.model_validate(rubric)


def test_quantitative_constraint_requires_complete_fields():
    constraint = {
        "constraint_id": "con_002",
        "description": "Maintain minimum liquidity.",
        "kind": "mandatory",
        "metric": "cash_balance",
        "threshold": 150000,
    }

    with pytest.raises(ValidationError):
        Constraint.model_validate(constraint)


def test_unexpected_scenario_fields_are_rejected():
    data = valid_scenario_data()
    data["unexpected_field"] = "not allowed"

    with pytest.raises(ValidationError):
        Scenario.model_validate(data)


def test_scoring_weights_sum_to_one():
    assert sum(SCORING_WEIGHTS.values()) == pytest.approx(1.0)


def test_all_scoring_dimensions_have_weights():
    assert set(SCORING_WEIGHTS) == set(RubricDimensionName)


def test_score_anchors_reject_out_of_range_values():
    with pytest.raises(ValidationError):
        RubricDimension.model_validate({
            "description": "Test dimension",
            "anchors": {
                0: "Zero",
                1: "One",
                2: "Two",
                3: "Three",
                5: "Five",
            },
        })