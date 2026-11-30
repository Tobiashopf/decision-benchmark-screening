from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


def test_fifth_financial_scenario_is_valid():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "evidence"
        / "dbs_evidence_005.json"
    )

    scenario = load_scenario(path)

    assert scenario.scenario_id == "dbs_evidence_005"
    assert scenario.category.value == "evidence_based"
    assert len(scenario.evidence) == 5
    assert len(scenario.constraints) == 3

    data = scenario.financial_data

    adjusted_erp = (
        data["erp_fy2025_gross_revenue_brl"]
        - data["identified_intercompany_duplicate_brl"]
    )
    assert adjusted_erp == data["erp_revenue_after_identified_duplicate_adjustment_brl"]

    adjusted_bank_credits = (
        data["fy2025_bank_credits_brl"]
        - data["identified_loan_proceeds_in_bank_credits_brl"]
        - data["identified_tax_refunds_in_bank_credits_brl"]
    )
    assert adjusted_bank_credits == data["bank_credits_after_identified_non_operating_items_brl"]

    revenue_difference = (
        data["audited_fy2025_revenue_brl"]
        - data["tax_filed_fy2025_revenue_brl"]
    )
    assert revenue_difference == 400000

    assert data["complete_erp_transaction_reconciliation_available"] is False
    assert data["complete_bank_to_revenue_reconciliation_available"] is False
    assert data["signed_contracts_for_all_forecast_orders_available"] is False