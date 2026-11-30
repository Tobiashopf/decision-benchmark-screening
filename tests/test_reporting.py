import json

import pytest

from decision_benchmark.reporting import (
    build_evaluation_report,
    build_evaluation_summary,
    save_evaluation_report,
    save_evaluation_summary,
)
from decision_benchmark.schemas import (
    DimensionScore,
    EvaluationResult,
    EvaluationStatus,
    RubricDimensionName,
)


def make_result(
    scenario_id,
    score,
    status,
    evaluator_type="human",
    critical_failures=None,
):
    dimension_scores = {
        dimension: DimensionScore(
            score=score,
            rationale="Test rationale.",
        )
        for dimension in RubricDimensionName
    }

    return EvaluationResult(
        scenario_id=scenario_id,
        numerical_score=score * 25,
        evaluation_status=status,
        dimension_scores=dimension_scores,
        critical_failures_triggered=critical_failures or [],
        evaluator_notes="Test evaluation.",
        evaluator_type=evaluator_type,
        evaluator_version="test-1.0",
        evaluated_at="2026-11-30T12:00:00+00:00",
    )


def test_build_evaluation_report():
    result = make_result(
        "dbs_evidence_001",
        4,
        EvaluationStatus.APPROVED,
    )

    report = build_evaluation_report(result)

    assert report["report_schema_version"] == "1.0"
    assert report["evaluation"]["scenario_id"] == "dbs_evidence_001"
    assert report["evaluation"]["numerical_score"] == 100
    assert report["evaluation"]["evaluation_status"] == "approved"


def test_save_evaluation_report_creates_json(tmp_path):
    result = make_result(
        "dbs_evidence_001",
        4,
        EvaluationStatus.APPROVED,
    )
    output_path = tmp_path / "nested" / "report.json"

    report = save_evaluation_report(result, output_path)

    assert output_path.exists()
    saved_report = json.loads(output_path.read_text(encoding="utf-8"))
    assert saved_report == report


def test_build_evaluation_summary():
    results = [
        make_result(
            "dbs_evidence_001",
            4,
            EvaluationStatus.APPROVED,
            "human",
        ),
        make_result(
            "dbs_constraints_001",
            0,
            EvaluationStatus.FAILED,
            "deterministic",
        ),
        make_result(
            "dbs_uncertainty_001",
            4,
            EvaluationStatus.CRITICAL_FAILURE,
            "llm_assisted",
            ["critical test failure"],
        ),
    ]

    summary = build_evaluation_summary(results)

    assert summary["total_evaluations"] == 3
    assert summary["status_counts"] == {
        "approved": 1,
        "failed": 1,
        "critical_failure": 1,
    }
    assert summary["evaluator_type_counts"] == {
        "deterministic": 1,
        "human": 1,
        "llm_assisted": 1,
    }
    assert summary["score_statistics"] == {
        "mean": 66.67,
        "minimum": 0,
        "maximum": 100,
    }


def test_build_evaluation_summary_rejects_empty_results():
    with pytest.raises(ValueError, match="At least one evaluation"):
        build_evaluation_summary([])


def test_save_evaluation_summary_creates_json(tmp_path):
    results = [
        make_result(
            "dbs_evidence_001",
            4,
            EvaluationStatus.APPROVED,
        ),
        make_result(
            "dbs_constraints_001",
            0,
            EvaluationStatus.FAILED,
        ),
    ]
    output_path = tmp_path / "reports" / "summary.json"

    summary = save_evaluation_summary(results, output_path)

    assert output_path.exists()
    saved_summary = json.loads(output_path.read_text(encoding="utf-8"))
    assert saved_summary == summary
    assert saved_summary["total_evaluations"] == 2