"""JSON reporting for benchmark evaluation results."""

import json
from pathlib import Path
from statistics import fmean
from typing import Sequence

from decision_benchmark.schemas import EvaluationResult, EvaluationStatus


def build_evaluation_report(
    result: EvaluationResult,
) -> dict:
    """Build a serializable report for one evaluation."""

    return {
        "report_schema_version": "1.0",
        "evaluation": result.model_dump(mode="json"),
    }


def save_evaluation_report(
    result: EvaluationResult,
    output_path: str | Path,
) -> dict:
    """Save one evaluation report as JSON."""

    report = build_evaluation_report(result)
    destination = Path(output_path)

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    return report


def build_evaluation_summary(
    results: Sequence[EvaluationResult],
) -> dict:
    """Build aggregate statistics from completed evaluations."""

    if not results:
        raise ValueError("At least one evaluation result is required.")

    scores = [result.numerical_score for result in results]

    status_counts = {
        status.value: sum(
            result.evaluation_status == status
            for result in results
        )
        for status in EvaluationStatus
    }

    evaluator_types = sorted(
        {result.evaluator_type for result in results}
    )

    evaluator_counts = {
        evaluator_type: sum(
            result.evaluator_type == evaluator_type
            for result in results
        )
        for evaluator_type in evaluator_types
    }

    return {
        "report_schema_version": "1.0",
        "total_evaluations": len(results),
        "status_counts": status_counts,
        "evaluator_type_counts": evaluator_counts,
        "score_statistics": {
            "mean": round(fmean(scores), 2),
            "minimum": min(scores),
            "maximum": max(scores),
        },
    }


def save_evaluation_summary(
    results: Sequence[EvaluationResult],
    output_path: str | Path,
) -> dict:
    """Save aggregate evaluation statistics as JSON."""

    summary = build_evaluation_summary(results)
    destination = Path(output_path)

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    return summary