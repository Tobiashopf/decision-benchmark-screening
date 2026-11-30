from datetime import datetime

import pytest

from decision_benchmark.schemas import (
    DimensionScore,
    EvaluationStatus,
    RubricDimensionName,
)
from decision_benchmark.scoring import (
    build_evaluation_result,
    calculate_weighted_score,
    determine_status,
)


def make_scores(values=None):
    if values is None:
        values = {dimension: 4 for dimension in RubricDimensionName}

    return {
        dimension: DimensionScore(
            score=score,
            rationale="Test rationale",
        )
        for dimension, score in values.items()
    }


def test_weighted_score_all_dimensions_maximum():
    assert calculate_weighted_score(make_scores()) == 100.0


def test_weighted_score_all_dimensions_zero():
    values = {dimension: 0 for dimension in RubricDimensionName}

    assert calculate_weighted_score(make_scores(values)) == 0.0


def test_weighted_score_known_values():
    values = {
        RubricDimensionName.EVIDENCE_QUALITY: 4,
        RubricDimensionName.DECISION_QUALITY: 3,
        RubricDimensionName.CONSTRAINT_COMPLIANCE: 2,
        RubricDimensionName.UNCERTAINTY_MANAGEMENT: 1,
        RubricDimensionName.TRADE_OFF_ANALYSIS: 0,
    }

    assert calculate_weighted_score(make_scores(values)) == 57.5


def test_weighted_score_rejects_missing_dimension():
    values = {
        dimension: 4
        for dimension in RubricDimensionName
        if dimension != RubricDimensionName.EVIDENCE_QUALITY
    }

    with pytest.raises(ValueError, match="exactly five dimensions"):
        calculate_weighted_score(make_scores(values))


def test_status_approved_at_threshold():
    assert determine_status(80, (), 80) == EvaluationStatus.APPROVED


def test_status_failed_below_threshold():
    assert determine_status(79.99, (), 80) == EvaluationStatus.FAILED


def test_critical_failure_overrides_high_score():
    assert (
        determine_status(100, ("mandatory constraint breached",), 80)
        == EvaluationStatus.CRITICAL_FAILURE
    )


@pytest.mark.parametrize("threshold", [-1, 101, float("nan"), float("inf")])
def test_status_rejects_invalid_threshold(threshold):
    with pytest.raises(ValueError, match="Approval threshold"):
        determine_status(80, (), threshold)


def test_build_evaluation_result():
    result = build_evaluation_result(
        scenario_id="dbs_evidence_001",
        dimension_scores=make_scores(),
        approval_threshold=80,
    )

    assert result.numerical_score == 100.0
    assert result.evaluation_status == EvaluationStatus.APPROVED
    assert result.scenario_id == "dbs_evidence_001"
    assert result.evaluator_type == "human"

    timestamp = datetime.fromisoformat(result.evaluated_at)
    assert timestamp.tzinfo is not None


def test_build_result_preserves_critical_failures():
    result = build_evaluation_result(
        scenario_id="dbs_evidence_001",
        dimension_scores=make_scores(),
        approval_threshold=80,
        critical_failures_triggered=["mandatory constraint breached"],
    )

    assert result.evaluation_status == EvaluationStatus.CRITICAL_FAILURE
    assert result.critical_failures_triggered == [
        "mandatory constraint breached"
    ]