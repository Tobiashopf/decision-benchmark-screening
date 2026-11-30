"""Deterministic weighted scoring for benchmark evaluations."""

from datetime import datetime, timezone
from math import isfinite
from typing import Mapping, Sequence

from decision_benchmark.schemas import (
    DimensionScore,
    EvaluationResult,
    EvaluationStatus,
    RubricDimensionName,
    SCORING_WEIGHTS,
)


def calculate_weighted_score(
    dimension_scores: Mapping[RubricDimensionName, DimensionScore],
) -> float:
    """Calculate a weighted score from zero to one hundred."""

    expected_dimensions = set(RubricDimensionName)
    actual_dimensions = set(dimension_scores.keys())

    if actual_dimensions != expected_dimensions:
        missing = expected_dimensions - actual_dimensions
        unexpected = actual_dimensions - expected_dimensions

        raise ValueError(
            f"Dimension scores must contain exactly five dimensions. "
            f"Missing: {missing}; unexpected: {unexpected}"
        )

    weighted_score = sum(
        (dimension_scores[dimension].score / 4) * weight * 100
        for dimension, weight in SCORING_WEIGHTS.items()
    )

    return round(weighted_score, 2)


def determine_status(
    numerical_score: float,
    critical_failures_triggered: Sequence[str],
    approval_threshold: float,
) -> EvaluationStatus:
    """Determine evaluation status using the score and critical failures."""

    if not isfinite(numerical_score) or not 0 <= numerical_score <= 100:
        raise ValueError("Numerical score must be between 0 and 100.")

    if not isfinite(approval_threshold) or not 0 <= approval_threshold <= 100:
        raise ValueError("Approval threshold must be between 0 and 100.")

    if critical_failures_triggered:
        return EvaluationStatus.CRITICAL_FAILURE

    if numerical_score >= approval_threshold:
        return EvaluationStatus.APPROVED

    return EvaluationStatus.FAILED


def build_evaluation_result(
    scenario_id: str,
    dimension_scores: Mapping[RubricDimensionName, DimensionScore],
    approval_threshold: float,
    critical_failures_triggered: Sequence[str] = (),
    evaluator_notes: str = "",
    evaluator_type: str = "human",
    evaluator_version: str = "0.1.0",
) -> EvaluationResult:
    """Build a validated evaluation result."""

    numerical_score = calculate_weighted_score(dimension_scores)

    evaluation_status = determine_status(
        numerical_score=numerical_score,
        critical_failures_triggered=critical_failures_triggered,
        approval_threshold=approval_threshold,
    )

    return EvaluationResult(
        scenario_id=scenario_id,
        numerical_score=numerical_score,
        evaluation_status=evaluation_status,
        dimension_scores=dict(dimension_scores),
        critical_failures_triggered=list(critical_failures_triggered),
        evaluator_notes=evaluator_notes,
        evaluator_type=evaluator_type,
        evaluator_version=evaluator_version,
        evaluated_at=datetime.now(timezone.utc).isoformat(),
    )