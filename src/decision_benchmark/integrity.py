"""SHA-256 manifest generation and verification for benchmark scenarios."""

import hashlib
import json
from pathlib import Path
from typing import Any


def build_scenario_manifest(
    scenarios_directory: str | Path,
) -> dict[str, str]:
    """Build a deterministic manifest of scenario JSON files."""

    root = Path(scenarios_directory)

    if not root.is_dir():
        raise FileNotFoundError(
            f"Scenarios directory does not exist: {root}"
        )

    files = sorted(path for path in root.rglob("*.json") if path.is_file())

    if not files:
        raise ValueError(f"No scenario JSON files found in: {root}")

    return {
        path.relative_to(root).as_posix(): hashlib.sha256(
            path.read_bytes()
        ).hexdigest()
        for path in files
    }


def save_scenario_manifest(
    scenarios_directory: str | Path,
    manifest_path: str | Path,
) -> dict[str, str]:
    """Generate and save a scenario manifest as JSON."""

    manifest = build_scenario_manifest(scenarios_directory)
    destination = Path(manifest_path)

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    return manifest


def verify_scenario_manifest(
    scenarios_directory: str | Path,
    manifest_path: str | Path,
) -> None:
    """Raise ValueError if files differ from the saved manifest."""

    manifest_file = Path(manifest_path)

    if not manifest_file.is_file():
        raise FileNotFoundError(
            f"Manifest file does not exist: {manifest_file}"
        )

    try:
        expected: Any = json.loads(
            manifest_file.read_text(encoding="utf-8")
        )
    except json.JSONDecodeError as exc:
        raise ValueError("Manifest contains invalid JSON.") from exc

    if not isinstance(expected, dict) or not all(
        isinstance(path, str) and isinstance(digest, str)
        for path, digest in expected.items()
    ):
        raise ValueError("Manifest must be a JSON object of string hashes.")

    root = Path(scenarios_directory)

    if not root.is_dir():
        raise FileNotFoundError(
            f"Scenarios directory does not exist: {root}"
        )

    files = sorted(path for path in root.rglob("*.json") if path.is_file())

    actual = {
        path.relative_to(root).as_posix(): hashlib.sha256(
            path.read_bytes()
        ).hexdigest()
        for path in files
    }

    expected_paths = set(expected)
    actual_paths = set(actual)

    missing = sorted(expected_paths - actual_paths)
    added = sorted(actual_paths - expected_paths)
    changed = sorted(
        path
        for path in expected_paths & actual_paths
        if expected[path] != actual[path]
    )

    if missing or added or changed:
        raise ValueError(
            "Scenario manifest verification failed. "
            f"Missing files: {missing}; "
            f"added files: {added}; "
            f"modified files: {changed}"
        )