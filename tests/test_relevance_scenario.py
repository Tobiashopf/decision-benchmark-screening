from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


def test_fourth_financial_scenario_is_valid():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "evidence"
        / "dbs_evidence_004.json"
    )

    scenario = load_scenario(path)

    assert scenario.scenario_id == "dbs_evidence_004"
    assert scenario.category.value == "evidence_based"
    assert len(scenario.evidence) == 6
    assert len(scenario.constraints) == 2

    data = scenario.financial_data

    current_ratio = (
        data["current_assets_brl"] / data["current_liabilities_brl"]
    )
    quick_ratio = (
        data["cash_and_cash_equivalents_brl"]
        + data["accounts_receivable_brl"]
    ) / data["current_liabilities_brl"]

    assert round(current_ratio, 2) == 1.17
    assert round(quick_ratio, 2) == 0.65

    concentration = (
        data["top_three_customer_receivables_brl"]
        / data["accounts_receivable_brl"]
    ) * 100
    assert round(concentration, 1) == 66.7

    assert data["receivables_aging_report_available"] is False
    assert data["inventory_aging_report_available"] is False
    assert data["customer_concentration_schedule_available"] is False