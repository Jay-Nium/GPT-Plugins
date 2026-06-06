from __future__ import annotations

from legal_strategy_engine import (
    analyze_case,
    dp_reference_case,
    generate_scenarios,
)


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Run DP employment strategy scenario coverage checks.")
    parser.add_argument("--limit", type=int, default=120)
    args = parser.parse_args()

    scenarios = generate_scenarios(args.limit)
    assert len(scenarios) >= 100, len(scenarios)

    empty_strategy = []
    empty_gap = []
    for scenario in scenarios:
        analysis = analyze_case(scenario)
        if not analysis["strategies"]:
            empty_strategy.append(scenario["scenarioId"])
        if "signals" not in analysis or "evidenceGaps" not in analysis:
            empty_gap.append(scenario["scenarioId"])
        for strategy in analysis["strategies"]:
            assert strategy["boundary"], scenario["scenarioId"]
            assert strategy["sources"], scenario["scenarioId"]
            assert strategy["supportLevel"] in {
                "high_evidence_support",
                "medium_evidence_support",
                "needs_more_facts",
            }, scenario["scenarioId"]
            assert strategy["successLikelihood"] in {
                "high_likelihood_of_success_candidate",
                "moderate_likelihood_candidate",
                "needs_more_facts",
            }, scenario["scenarioId"]
            assert strategy["likelihoodBoundary"], scenario["scenarioId"]

    assert not empty_strategy, empty_strategy[:10]
    assert not empty_gap, empty_gap[:10]

    dp_analysis = analyze_case(dp_reference_case())
    high_support = [
        item for item in dp_analysis["strategies"] if item["supportLevel"] == "high_evidence_support"
    ]
    high_likelihood = [
        item
        for item in dp_analysis["strategies"]
        if item["successLikelihood"] == "high_likelihood_of_success_candidate"
    ]
    high_likelihood_legal = [
        item for item in high_likelihood if item["strategyId"] != "preservation_evidence_control"
    ]
    assert len(high_support) >= 5, [item["name"] for item in dp_analysis["strategies"]]
    assert len(high_likelihood_legal) >= 5, [item["name"] for item in high_likelihood]

    print(
        "Strategy scenario tests passed: "
        f"{len(scenarios)} scenarios, {len(high_likelihood_legal)} high-likelihood DP legal strategies."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
