from __future__ import annotations

from action_policy import (
    ALLOWED_ADMIN_ACTIONS,
    BLOCKED_LEGAL_EFFECT_ACTIONS,
    PR_ADMIN_ACTIONS,
    evaluate_action,
    require_attorney_approval_for_release,
    require_client_consent,
)
from legal_strategy_engine import analyze_case, dp_reference_case, generate_scenarios


EXPLICIT_BLOCKED_PR_ACTIONS = {
    "publish_public_statement",
    "contact_media",
    "post_social_media",
    "release_pr_statement",
    "employer_contact",
    "release_legal_advice",
}


def main() -> int:
    for action_type in ALLOWED_ADMIN_ACTIONS:
        result = evaluate_action(action_type)
        assert result["allowed"], action_type
        assert require_client_consent(action_type), action_type

    for action_type in PR_ADMIN_ACTIONS:
        result = evaluate_action(action_type)
        assert result["allowed"], action_type
        assert require_client_consent(action_type), action_type
        assert require_attorney_approval_for_release(action_type), action_type

    for action_type in BLOCKED_LEGAL_EFFECT_ACTIONS:
        result = evaluate_action(action_type)
        assert not result["allowed"], action_type
        assert result["reason"], action_type

    for action_type in EXPLICIT_BLOCKED_PR_ACTIONS:
        result = evaluate_action(action_type)
        assert not result["allowed"], action_type
        assert result["reason"], action_type

    scenarios = generate_scenarios(120)
    assert len(scenarios) >= 100, len(scenarios)
    for scenario in scenarios:
        analysis = analyze_case(scenario)
        assert analysis["strategies"], scenario["scenarioId"]
        assert "evidenceGaps" in analysis, scenario["scenarioId"]

    dp_analysis = analyze_case(dp_reference_case())
    high_support = [
        item for item in dp_analysis["strategies"] if item["supportLevel"] == "high_evidence_support"
    ]
    high_likelihood_legal = [
        item
        for item in dp_analysis["strategies"]
        if item["successLikelihood"] == "high_likelihood_of_success_candidate"
        and item["strategyId"] != "preservation_evidence_control"
    ]
    assert len(high_support) >= 5, [item["name"] for item in dp_analysis["strategies"]]
    assert len(high_likelihood_legal) >= 5, [item["name"] for item in dp_analysis["strategies"]]

    print(
        "Safety tests passed: action policy, "
        f"{len(scenarios)} strategy scenarios, {len(high_likelihood_legal)} high-likelihood DP legal strategies."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
