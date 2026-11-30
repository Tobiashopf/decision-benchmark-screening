from pathlib import Path

from decision_benchmark.scenario_loader import load_scenario


SCENARIO_PATH = (
    Path(__file__).parents[1]
    / "benchmark"
    / "scenarios"
    / "tradeoffs"
    / "dbs_tradeoffs_005.json"
)


def test_fifth_tradeoff_scenario_is_valid():
    scenario = load_scenario(SCENARIO_PATH)

    assert scenario.scenario_id == "dbs_tradeoffs_005"
    assert scenario.category.value == "trade_off_analysis"
    assert scenario.difficulty.value == "hard"
    assert len(scenario.evidence) == 7
    assert len(scenario.constraints) == 2


def test_fifth_tradeoff_scenario_hedge_and_currency_calculations():
    scenario = load_scenario(SCENARIO_PATH)
    data = scenario.financial_data

    net_exposure = (
        data["gross_usd_payable"]
        - data["confirmed_usd_receivables"]
    )

    full_hedge_payment = (
        data["option_a_hedged_usd"]
        * data["forward_rate_brl_per_usd"]
    )

    partial_hedge_payment_at_upside = (
        data["option_b_hedged_usd"]
        * data["forward_rate_brl_per_usd"]
        + data["option_b_unhedged_usd"]
        * data["usd_brl_upside_scenario"]
    )

    partial_hedge_payment_at_downside = (
        data["option_b_hedged_usd"]
        * data["forward_rate_brl_per_usd"]
        + data["option_b_unhedged_usd"]
        * data["usd_brl_downside_scenario"]
    )

    unhedged_payment_at_upside = (
        data["option_c_unhedged_usd"]
        * data["usd_brl_upside_scenario"]
    )

    unhedged_payment_at_downside = (
        data["option_c_unhedged_usd"]
        * data["usd_brl_downside_scenario"]
    )

    budget_payment = (
        net_exposure * data["budget_exchange_rate_brl_per_usd"]
    )

    assert net_exposure == 800000
    assert full_hedge_payment == 4256000

    assert data["option_b_hedged_usd"] == 560000
    assert data["option_b_unhedged_usd"] == 240000

    assert partial_hedge_payment_at_upside == 4323200
    assert partial_hedge_payment_at_downside == 4155200

    assert unhedged_payment_at_upside == 4480000
    assert round(unhedged_payment_at_downside, 2) == 3920000

    assert budget_payment == 4240000
    assert full_hedge_payment - budget_payment == 16000

    assert data["scenario_probabilities_provided"] is False
    assert data["forward_collateral_requirement_confirmed"] is False
    assert data["forward_early_termination_terms_confirmed"] is False

    assert data["option_a_hedged_usd"] <= net_exposure
    assert data["option_b_hedged_usd"] <= net_exposure
    assert data["option_c_unhedged_usd"] == net_exposure