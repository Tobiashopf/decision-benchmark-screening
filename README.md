# Decision Benchmark Screening

A reproducible benchmark for evaluating financial decision quality in AI systems.

Decision Benchmark Screening evaluates financial decisions under incomplete or conflicting evidence, operational constraints, uncertainty, and competing objectives.

The project provides structured financial scenarios, explicit evaluation criteria, weighted scoring, integrity verification, and machine-readable evaluation reports.

## Project Scope

The benchmark contains 20 synthetic financial decision scenarios across four categories:

| Category | Scenarios | Focus |
|---|---:|---|
| Evidence-based decisions | 5 | Evidence quality, reliability, and conflicting information |
| Constraint handling | 5 | Mandatory and advisory constraints |
| Uncertainty management | 5 | Incomplete information and assumptions |
| Trade-off analysis | 5 | Competing objectives and financial trade-offs |
| **Total** | **20** | |

All scenarios use synthetic data and represent realistic financial decision-making challenges.

## Evaluation Methodology

Each scenario defines:

- Financial context and relevant data
- Evidence items and reliability levels
- Mandatory and advisory constraints
- Decision tasks
- Acceptable and unacceptable decisions
- Critical failure conditions
- A five-dimension evaluation rubric
- Reference notes

### Scoring dimensions

Each dimension is scored from 0 to 4.

| Dimension | Weight |
|---|---:|
| Evidence quality | 25% |
| Decision quality | 25% |
| Constraint compliance | 20% |
| Uncertainty management | 15% |
| Trade-off analysis | 15% |
| **Total** | **100%** |

The weighted score is normalized to a 0–100 scale:

`Weighted Score = Σ (Dimension Score / 4 × Dimension Weight × 100)`

The approval threshold is configurable.

### Critical failures

Critical failures are tracked separately from the numerical score.

If an evaluator identifies a critical failure, the evaluation status becomes `critical_failure`, regardless of the weighted score.

Otherwise:

- `approved`: score meets or exceeds the configured approval threshold.
- `failed`: score is below the configured approval threshold.

Critical failures are supplied by the evaluator; they are not automatically detected by the scoring module.

## Architecture

| Component | Responsibility |
|---|---|
| `schemas.py` | Typed data contracts and validation |
| `scenario_loader.py` | Scenario loading and validation |
| `scoring.py` | Weighted scoring and evaluation status |
| `integrity.py` | SHA-256 manifest generation and verification |
| `reporting.py` | Evaluation reports and aggregate summaries |
| `cli.py` | Command-line interface |

Scenario definitions are stored under `benchmark/scenarios/`.

The SHA-256 manifest is stored at `benchmark/schemas/scenario_manifest.json`.

## Installation

Requires Python 3.10 or newer.

Clone the repository:

```bash
git clone https://github.com/Tobiashopf/decision-benchmark-screening.git
cd decision-benchmark-screening
```

Create and activate a virtual environment.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project and development dependencies:

```powershell
python -m pip install -e ".[dev]"
```

## Usage

### List available scenarios

```bash
decision-benchmark list-scenarios
```

### Verify scenario integrity

```bash
decision-benchmark verify-manifest
```

### Run tests

```bash
python -m pytest
```

### Run tests with coverage

```bash
python -m pytest --cov=decision_benchmark --cov-report=term-missing
```

## Evaluation Reports

The reporting module supports:

- Individual evaluation reports in JSON format
- Aggregate summaries across evaluation results
- Score statistics, including mean, minimum, and maximum
- Evaluation counts grouped by status and evaluator type

Reports are generated from validated evaluation results. The reporting module does not independently judge model responses.

## Reproducibility and Integrity

The benchmark includes:

- Explicit scenario identifiers
- Structured and validated JSON contracts
- Version-controlled scenario definitions
- SHA-256 integrity verification
- Explicit scoring weights
- Recorded evaluator type and version
- Evaluation timestamps
- Machine-readable reports

Changes to scenario files require an intentional manifest update.

## Limitations

The current implementation has a deliberately defined scope:

- Scenarios use synthetic financial data.
- The project does not currently execute AI models or generate model responses.
- Semantic evaluation of model responses is not automated.
- Scores and critical failure decisions are supplied by an evaluator.
- The scoring module calculates results from structured dimension scores; it does not determine those scores itself.
- The command-line interface currently supports scenario listing and manifest verification.
- The benchmark does not claim resistance to training-data contamination or benchmark leakage.

LLM-assisted evaluation may be incorporated as an additional evaluation method, but it should not be treated as an independent source of ground truth.

## Technology Stack

- Python
- Pydantic
- Pytest
- JSON
- SHA-256
- argparse

## Project Status

**Current milestone: Core MVP implementation.**

Implemented:

- 20 structured financial decision scenarios
- Validated scenario and evaluation schemas
- Weighted scoring engine
- Critical failure handling
- SHA-256 manifest generation and verification
- JSON evaluation reporting and aggregate summaries
- Installable command-line interface
- Automated test suite

The project provides a transparent and extensible foundation for evaluating financial decision quality in AI systems.