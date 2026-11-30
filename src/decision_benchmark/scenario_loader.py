"""Load and validate benchmark scenarios from JSON files."""

import json
from pathlib import Path

from pydantic import ValidationError

from decision_benchmark.schemas import Scenario


def load_scenario(path: str | Path) -> Scenario:
    """Load and validate a single scenario JSON file."""
    scenario_path = Path(path)

    if not scenario_path.is_file():
        raise FileNotFoundError(
            f"Scenario file not found: {scenario_path}"
        )

    try:
        raw_data = json.loads(
            scenario_path.read_text(encoding="utf-8")
        )
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in {scenario_path}: {exc}"
        ) from exc

    try:
        return Scenario.model_validate(raw_data)
    except ValidationError as exc:
        raise ValueError(
            f"Scenario validation failed for {scenario_path}:\n{exc}"
        ) from exc


def load_scenarios(directory: str | Path) -> list[Scenario]:
    """Load all JSON scenarios recursively from a directory."""
    scenario_dir = Path(directory)

    if not scenario_dir.is_dir():
        raise NotADirectoryError(
            f"Scenario directory not found: {scenario_dir}"
        )

    files = sorted(scenario_dir.rglob("*.json"))

    if not files:
        raise ValueError(
            f"No JSON scenario files found in {scenario_dir}"
        )

    scenarios = [load_scenario(path) for path in files]

    scenario_ids = [scenario.scenario_id for scenario in scenarios]
    duplicates = sorted({
        scenario_id
        for scenario_id in scenario_ids
        if scenario_ids.count(scenario_id) > 1
    })

    if duplicates:
        raise ValueError(
            f"Duplicate scenario IDs found: {duplicates}"
        )

    return scenarios