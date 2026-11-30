import pytest

from decision_benchmark import cli


def test_list_scenarios(capsys):
    exit_code = cli.main(["list-scenarios"])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Total scenarios: 20" in captured.out
    assert "dbs_evidence_001" in captured.out
    assert "evidence_based" in captured.out


def test_verify_manifest(capsys):
    exit_code = cli.main(["verify-manifest"])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Scenario manifest verification: PASSED" in captured.out


def test_verify_manifest_handles_failure(monkeypatch, capsys):
    def raise_verification_error(*args, **kwargs):
        raise ValueError("Test verification failure.")

    monkeypatch.setattr(
        cli,
        "verify_scenario_manifest",
        raise_verification_error,
    )

    exit_code = cli.main(["verify-manifest"])

    captured = capsys.readouterr()

    assert exit_code == 1
    assert "Error: Test verification failure." in captured.err


def test_cli_requires_subcommand():
    with pytest.raises(SystemExit) as exc_info:
        cli.main([])

    assert exc_info.value.code == 2