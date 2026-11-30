"""Validated data contracts for Decision Benchmark Screening."""

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        validate_assignment=True,
    )


class ScenarioCategory(str, Enum):
    EVIDENCE_BASED = "evidence_based"
    CONSTRAINT_HANDLING = "constraint_handling"
    UNCERTAINTY_MANAGEMENT = "uncertainty_management"
    TRADE_OFF_ANALYSIS = "trade_off_analysis"


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class EvidenceReliability(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    UNKNOWN = "unknown"


class ConstraintKind(str, Enum):
    MANDATORY = "mandatory"
    ADVISORY = "advisory"


class ConstraintOperator(str, Enum):
    LESS_THAN = "lt"
    LESS_THAN_OR_EQUAL = "lte"
    EQUAL = "eq"
    GREATER_THAN_OR_EQUAL = "gte"
    GREATER_THAN = "gt"


class RubricDimensionName(str, Enum):
    EVIDENCE_QUALITY = "evidence_quality"
    DECISION_QUALITY = "decision_quality"
    CONSTRAINT_COMPLIANCE = "constraint_compliance"
    UNCERTAINTY_MANAGEMENT = "uncertainty_management"
    TRADE_OFF_ANALYSIS = "trade_off_analysis"


SCORING_WEIGHTS = {
    RubricDimensionName.EVIDENCE_QUALITY: 0.25,
    RubricDimensionName.DECISION_QUALITY: 0.25,
    RubricDimensionName.CONSTRAINT_COMPLIANCE: 0.20,
    RubricDimensionName.UNCERTAINTY_MANAGEMENT: 0.15,
    RubricDimensionName.TRADE_OFF_ANALYSIS: 0.15,
}


class EvidenceItem(StrictModel):
    evidence_id: str = Field(min_length=1)
    source: str = Field(min_length=1)
    description: str = Field(min_length=1)
    reliability: EvidenceReliability
    date: str | None = None
    notes: str | None = None


class Constraint(StrictModel):
    constraint_id: str = Field(min_length=1)
    description: str = Field(min_length=1)
    kind: ConstraintKind
    metric: str | None = None
    operator: ConstraintOperator | None = None
    threshold: float | None = None
    unit: str | None = None

    @model_validator(mode="after")
    def validate_quantitative_constraint(self):
        quantitative_fields = (
            self.metric,
            self.operator,
            self.threshold,
        )

        if any(value is not None for value in quantitative_fields):
            if not all(value is not None for value in quantitative_fields):
                raise ValueError(
                    "Quantitative constraints require metric, operator, "
                    "and threshold together."
                )

        return self


class RubricDimension(StrictModel):
    description: str = Field(min_length=1)
    anchors: dict[int, str]

    @field_validator("anchors")
    @classmethod
    def validate_score_anchors(cls, value):
        expected_scores = {0, 1, 2, 3, 4}

        if set(value.keys()) != expected_scores:
            raise ValueError(
                "Each rubric dimension must define exactly scores 0, 1, 2, 3, and 4."
            )

        if any(not description.strip() for description in value.values()):
            raise ValueError("Rubric anchor descriptions cannot be empty.")

        return value


class Scenario(StrictModel):
    scenario_id: str = Field(
        pattern=r"^[a-z][a-z0-9_]{2,63}$"
    )
    category: ScenarioCategory
    difficulty: Difficulty
    context: str = Field(min_length=20)
    financial_data: dict[str, str | int | float | bool | None]
    evidence: list[EvidenceItem] = Field(min_length=1)
    constraints: list[Constraint] = Field(default_factory=list)
    task: str = Field(min_length=10)
    acceptable_decisions: list[str] = Field(min_length=1)
    unacceptable_decisions: list[str] = Field(min_length=1)
    critical_failures: list[str] = Field(min_length=1)
    rubric: dict[RubricDimensionName, RubricDimension]
    reference_notes: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_rubric_dimensions(self):
        expected = set(RubricDimensionName)
        actual = set(self.rubric.keys())

        if actual != expected:
            missing = expected - actual
            extra = actual - expected
            raise ValueError(
                f"Rubric must contain all five dimensions. "
                f"Missing: {missing}; unexpected: {extra}"
            )

        return self


class EvaluationStatus(str, Enum):
    APPROVED = "approved"
    FAILED = "failed"
    CRITICAL_FAILURE = "critical_failure"


class DimensionScore(StrictModel):
    score: int = Field(ge=0, le=4)
    rationale: str = Field(min_length=1)


class EvaluationResult(StrictModel):
    scenario_id: str
    numerical_score: float = Field(ge=0, le=100)
    evaluation_status: EvaluationStatus
    dimension_scores: dict[RubricDimensionName, DimensionScore]
    critical_failures_triggered: list[str] = Field(default_factory=list)
    evaluator_notes: str = ""
    evaluator_type: Literal["human", "deterministic", "llm_assisted"]
    evaluator_version: str = Field(min_length=1)
    evaluated_at: str = Field(min_length=1)