from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


def test_third_financial_scenario_is_valid():
    path = (
        Path(__file__).resolve().parents[1]
        / "benchmark"
        / "scenarios"
        / "evidence"
        / "dbs_evidence_003.json"
    )

    scenario = load_scenario(path)

    assert scenario.scenario_id == "dbs_evidence_003"
    assert scenario.category.value == "evidence_based"
    assert len(scenario.evidence) == 5
    assert len(scenario.rubric) == 5

    data = scenario.financial_data

    adjusted_ebitda = (
        data["nine_month_2026_reported_ebitda_brl"]
        - data["nine_month_2026_insurance_settlement_brl"]
    )
    assert adjusted_ebitda == data["nine_month_2026_adjusted_ebitda_brl"]

    revenue_growth = (
        data["nine_month_2026_revenue_brl"]
        / data["nine_month_2025_revenue_brl"]
        - 1
    ) * 100
    assert round(revenue_growth, 2) == 17.86

    adjusted_ebitda_growth = (
        adjusted_ebitda / data["nine_month_2025_ebitda_brl"] - 1
    ) * 100
    assert round(adjusted_ebitda_growth, 2) == 33.33

    assert scenario.constraints == []