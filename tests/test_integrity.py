import hashlib
import json

import pytest

from decision_benchmark.integrity import (
    build_scenario_manifest,
    save_scenario_manifest,
    verify_scenario_manifest,
)


def create_scenario(directory, filename, content='{"scenario_id": "test_001"}'):
    path = directory / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def test_manifest_generates_sha256_hashes(tmp_path):
    scenarios = tmp_path / "scenarios"
    scenarios.mkdir()

    scenario = create_scenario(scenarios, "test_001.json")
    manifest = build_scenario_manifest(scenarios)

    expected_hash = hashlib.sha256(scenario.read_bytes()).hexdigest()

    assert manifest == {"test_001.json": expected_hash}


def test_manifest_is_deterministic(tmp_path):
    scenarios = tmp_path / "scenarios"
    scenarios.mkdir()

    create_scenario(scenarios, "b.json")
    create_scenario(scenarios, "a.json")

    first = build_scenario_manifest(scenarios)
    second = build_scenario_manifest(scenarios)

    assert first == second
    assert list(first) == ["a.json", "b.json"]


def test_save_and_verify_manifest(tmp_path):
    scenarios = tmp_path / "scenarios"
    scenarios.mkdir()
    create_scenario(scenarios, "test_001.json")

    manifest_path = tmp_path / "manifest.json"

    saved = save_scenario_manifest(scenarios, manifest_path)

    assert manifest_path.is_file()
    assert json.loads(manifest_path.read_text(encoding="utf-8")) == saved

    verify_scenario_manifest(scenarios, manifest_path)


def test_verification_detects_modified_file(tmp_path):
    scenarios = tmp_path / "scenarios"
    scenarios.mkdir()

    scenario = create_scenario(scenarios, "test_001.json")
    manifest_path = tmp_path / "manifest.json"

    save_scenario_manifest(scenarios, manifest_path)
    scenario.write_text('{"scenario_id": "modified"}', encoding="utf-8")

    with pytest.raises(ValueError, match="modified files"):
        verify_scenario_manifest(scenarios, manifest_path)


def test_verification_detects_added_file(tmp_path):
    scenarios = tmp_path / "scenarios"
    scenarios.mkdir()

    create_scenario(scenarios, "test_001.json")
    manifest_path = tmp_path / "manifest.json"

    save_scenario_manifest(scenarios, manifest_path)
    create_scenario(scenarios, "test_002.json")

    with pytest.raises(ValueError, match="added files"):
        verify_scenario_manifest(scenarios, manifest_path)


def test_verification_detects_missing_file(tmp_path):
    scenarios = tmp_path / "scenarios"
    scenarios.mkdir()

    scenario = create_scenario(scenarios, "test_001.json")
    manifest_path = tmp_path / "manifest.json"

    save_scenario_manifest(scenarios, manifest_path)
    scenario.unlink()

    with pytest.raises(ValueError, match="Missing files"):
        verify_scenario_manifest(scenarios, manifest_path)


def test_manifest_rejects_empty_directory(tmp_path):
    scenarios = tmp_path / "scenarios"
    scenarios.mkdir()

    with pytest.raises(ValueError, match="No scenario JSON files"):
        build_scenario_manifest(scenarios)


def test_manifest_rejects_missing_directory(tmp_path):
    with pytest.raises(FileNotFoundError):
        build_scenario_manifest(tmp_path / "missing")


def test_verification_rejects_invalid_json_manifest(tmp_path):
    scenarios = tmp_path / "scenarios"
    scenarios.mkdir()
    create_scenario(scenarios, "test_001.json")

    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text("{invalid", encoding="utf-8")

    with pytest.raises(ValueError, match="invalid JSON"):
        verify_scenario_manifest(scenarios, manifest_path)