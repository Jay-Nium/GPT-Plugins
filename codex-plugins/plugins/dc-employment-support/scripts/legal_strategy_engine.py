from __future__ import annotations

import json
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from typing import Any


OFFICIAL_SOURCES = {
    "ohr_complaint": "https://ohr.dc.gov/service/file-discrimination-complaint",
    "ohr_employment": "https://ohr.dc.gov/node/1808361",
    "ohr_attorney_drafted": "https://ohr.dc.gov/featured-content/attorney%E2%80%91drafted-charges-program-guidance",
    "eeoc_time_limits": "https://www.eeoc.gov/time-limits-filing-charge",
    "eeoc_accommodation": "https://www.eeoc.gov/laws/guidance/enforcement-guidance-reasonable-accommodation-and-undue-hardship-under-ada",
    "eeoc_retaliation": "https://www.eeoc.gov/laws/guidance/enforcement-guidance-retaliation-and-related-issues",
    "dc_civil_actions": "https://www.dccourts.gov/superior-court/superior-court-divisions/civil-division/civil-actions",
}


LEGAL_BOUNDARY = (
    "Attorney-review required. This engine provides evidence organization, legal information, "
    "and strategy candidates, not final legal advice or filing instructions."
)


@dataclass(frozen=True)
class Strategy:
    strategy_id: str
    name: str
    min_score: int
    high_likelihood_score: int
    signal_weights: dict[str, int]
    required_sources: tuple[str, ...]
    next_steps: tuple[str, ...]
    risks: tuple[str, ...]
    success_factors: tuple[str, ...]
    risk_signals: tuple[str, ...] = ()


STRATEGIES = [
    Strategy(
        strategy_id="ohr_supplemental_evidence",
        name="OHR supplemental evidence response",
        min_score=72,
        high_likelihood_score=74,
        signal_weights={
            "ohr_active": 28,
            "ohr_requested_items": 20,
            "documents_present": 12,
            "timeline_present": 10,
            "dc_work": 8,
            "attorney_packet_needed": 8,
        },
        required_sources=("ohr_complaint", "ohr_employment", "ohr_attorney_drafted"),
        next_steps=(
            "Build a document-by-document appendix keyed to OHR's requested items.",
            "Prepare a short chronology with exact dates, sources, and open gaps.",
            "Separate factual assertions from attorney-review legal framing.",
        ),
        risks=(
            "Missing requested documents may weaken intake support.",
            "Unclear dates may affect jurisdiction or timeliness screens.",
        ),
        success_factors=("ohr_active", "ohr_requested_items", "documents_present", "dc_work", "incident_dates_present"),
        risk_signals=("missing_core_ohr_items", "unclear_jurisdiction"),
    ),
    Strategy(
        strategy_id="failure_to_accommodate",
        name="Failure-to-accommodate and implementation theory",
        min_score=70,
        high_likelihood_score=76,
        signal_weights={
            "disability_disclosed": 16,
            "accommodation_requested": 18,
            "medical_support": 14,
            "employer_knowledge": 10,
            "implementation_dispute": 18,
            "interactive_process_issue": 12,
            "dc_work": 6,
        },
        required_sources=("ohr_employment", "eeoc_accommodation"),
        next_steps=(
            "Map request, provider support, employer response, approved terms, and implementation limits.",
            "Identify exact wording that made accommodations hard to use.",
            "Draft attorney-review questions about reasonableness, undue hardship, and effective alternatives.",
        ),
        risks=(
            "Approval on paper may complicate proof unless implementation problems are documented.",
            "Some accommodation terms may require more medical or job-duty detail.",
        ),
        success_factors=("disability_disclosed", "accommodation_requested", "medical_support", "employer_knowledge", "implementation_dispute"),
        risk_signals=("missing_medical_support", "missing_accommodation_request", "unclear_jurisdiction"),
    ),
    Strategy(
        strategy_id="retaliation_timeline",
        name="Retaliation chronology and causation theory",
        min_score=68,
        high_likelihood_score=78,
        signal_weights={
            "protected_activity": 20,
            "ohr_active": 14,
            "adverse_action": 18,
            "temporal_proximity": 12,
            "escalating_scrutiny": 8,
            "exclusion_evidence": 10,
            "performance_review_issue": 8,
        },
        required_sources=("ohr_employment", "eeoc_retaliation", "eeoc_time_limits"),
        next_steps=(
            "Create a protected-activity-to-adverse-action timeline.",
            "Flag gaps where evidence is needed to show timing, knowledge, and causation.",
            "Prepare attorney-review alternatives for internal, OHR, EEOC, or preservation-only posture.",
        ),
        risks=(
            "Pre-existing workplace conflict may create non-retaliatory explanations.",
            "Causation may need stronger comparator, timing, or statement evidence.",
        ),
        success_factors=("protected_activity", "adverse_action", "temporal_proximity", "employer_knowledge", "documents_present"),
        risk_signals=("no_clear_adverse_action", "weak_causation", "unclear_jurisdiction"),
    ),
    Strategy(
        strategy_id="disability_pretext",
        name="Disability-linked performance framing and pretext theory",
        min_score=68,
        high_likelihood_score=74,
        signal_weights={
            "performance_review_issue": 18,
            "emotional_regulation_language": 18,
            "employer_knowledge": 12,
            "medical_support": 8,
            "adverse_action": 12,
            "differential_treatment": 10,
            "documents_present": 8,
        },
        required_sources=("ohr_employment", "eeoc_accommodation"),
        next_steps=(
            "Compare performance language against known disability-related accommodation needs.",
            "Collect drafts, reviews, emails, and witness context about how the performance narrative developed.",
            "Separate protected disability-related behavior from legitimate performance expectations for attorney review.",
        ),
        risks=(
            "Workplace disagreement alone is not enough; disability-linked evidence matters.",
            "Employer may argue legitimate performance or communication reasons.",
        ),
        success_factors=("performance_review_issue", "emotional_regulation_language", "employer_knowledge", "medical_support", "documents_present"),
        risk_signals=("missing_performance_review", "weak_disability_link", "unclear_jurisdiction"),
    ),
    Strategy(
        strategy_id="interactive_process_repair",
        name="Interactive-process clarification and record-preservation strategy",
        min_score=64,
        high_likelihood_score=68,
        signal_weights={
            "accommodation_requested": 14,
            "implementation_dispute": 18,
            "unclear_accommodation_terms": 18,
            "meeting_transcript": 10,
            "ongoing_employment": 8,
            "written_followup_needed": 10,
        },
        required_sources=("ohr_employment", "eeoc_accommodation"),
        next_steps=(
            "Prepare a locked attorney-review clarification memo listing each accommodation and operational question.",
            "Convert vague terms into concrete implementation questions without sending anything externally.",
            "Create reminders to capture future requests, responses, and outcomes.",
        ),
        risks=(
            "Client-side drafts must not be sent to the employer without attorney approval.",
            "Overbroad requests may distract from the strongest implementation gaps.",
        ),
        success_factors=("accommodation_requested", "implementation_dispute", "unclear_accommodation_terms", "meeting_transcript", "ongoing_employment"),
        risk_signals=("missing_accommodation_request", "no_ongoing_employment", "unclear_jurisdiction"),
    ),
    Strategy(
        strategy_id="damages_remedies",
        name="Damages and remedies documentation strategy",
        min_score=60,
        high_likelihood_score=62,
        signal_weights={
            "damages_claimed": 16,
            "merit_increase_issue": 12,
            "emotional_distress": 10,
            "expense_evidence": 8,
            "role_change": 10,
            "leave_or_medical_time": 8,
            "documents_present": 8,
        },
        required_sources=("ohr_complaint", "ohr_employment"),
        next_steps=(
            "Create a damages ledger with compensation, benefits, expenses, leave, and emotional-distress evidence.",
            "Tie requested remedies to specific factual harms and documents.",
            "Flag damages categories needing attorney review or corroboration.",
        ),
        risks=(
            "Unquantified damages may limit settlement posture.",
            "Sensitive medical details should be minimized and reviewed before sharing.",
        ),
        success_factors=("damages_claimed", "documents_present", "role_change", "leave_or_medical_time", "expense_evidence"),
        risk_signals=("unquantified_damages", "privacy_sensitive"),
    ),
    Strategy(
        strategy_id="dual_forum_timing",
        name="OHR/EEOC/court timing and forum-preservation strategy",
        min_score=58,
        high_likelihood_score=60,
        signal_weights={
            "dc_work": 10,
            "incident_dates_present": 12,
            "ohr_active": 12,
            "eeoc_possible": 10,
            "adverse_action": 8,
            "attorney_packet_needed": 8,
        },
        required_sources=("ohr_complaint", "eeoc_time_limits", "dc_civil_actions"),
        next_steps=(
            "Screen OHR one-year, EEOC 180/300-day, and civil-action pathways for attorney review.",
            "List each alleged event separately because timing can differ by event.",
            "Create calendar holds that remain labeled attorney-review deadline screens.",
        ),
        risks=(
            "Deadline calculations are fact-sensitive and not final without attorney review.",
            "Forum choice can affect remedies, timing, and litigation posture.",
        ),
        success_factors=("dc_work", "incident_dates_present", "ohr_active", "eeoc_possible", "adverse_action"),
        risk_signals=("unclear_jurisdiction", "missing_incident_dates"),
    ),
    Strategy(
        strategy_id="preservation_evidence_control",
        name="Evidence preservation and source-control strategy",
        min_score=55,
        high_likelihood_score=58,
        signal_weights={
            "documents_present": 14,
            "meeting_transcript": 14,
            "emails_present": 12,
            "ohr_requested_items": 10,
            "witnesses_possible": 8,
            "privacy_sensitive": 8,
        },
        required_sources=("ohr_complaint",),
        next_steps=(
            "Index every source with date, author, issue tags, and sensitivity notes.",
            "Create a missing-evidence request list for the client only.",
            "Preserve originals and prepare redacted attorney-review copies.",
        ),
        risks=(
            "Transcript attribution errors should be checked against recordings or meeting notes.",
            "Medical and third-party information may need redaction.",
        ),
        success_factors=("documents_present", "meeting_transcript", "emails_present", "ohr_requested_items", "privacy_sensitive"),
        risk_signals=("privacy_sensitive",),
    ),
]


def _text(case: dict[str, Any]) -> str:
    return json.dumps(case, ensure_ascii=False).lower()


def detect_signals(case: dict[str, Any]) -> dict[str, bool]:
    text = _text(case)
    known_timeline = case.get("knownTimeline") or case.get("timeline") or []
    inventory = case.get("evidenceInventory") or case.get("documents") or []
    requested = case.get("ohrRequestedItems") or []
    work_location = str(case.get("workLocation") or case.get("jurisdiction") or "")
    signals = {
        "dc_work": "dc" in work_location.lower() or "washington" in work_location.lower(),
        "disability_disclosed": "disability disclosure" in text or "diagnosis" in text or "disability" in text,
        "accommodation_requested": "accommodation request" in text or "reasonable accommodation" in text,
        "medical_support": "provider" in text or "treatment" in text or "medical" in text or "therapy" in text,
        "employer_knowledge": "employer" in text or "manager" in text or "hr" in text or "leadership" in text,
        "implementation_dispute": "implementation" in text or "approved accommodation" in text or "caveat" in text or "when feasible" in text,
        "interactive_process_issue": "interactive process" in text or "follow-up meeting" in text or "clarification" in text,
        "unclear_accommodation_terms": "unclear" in text or "when feasible" in text or "operationally practical" in text,
        "protected_activity": "ohr" in text or "complaint" in text or "accommodation request" in text or "mediation" in text,
        "ohr_active": "ohr" in text or "office of human rights" in text,
        "adverse_action": any(term in text for term in ["termination", "discipline", "performance review", "merit increase", "role dissolution", "excluded", "exclusion"]),
        "temporal_proximity": len(known_timeline) >= 3,
        "escalating_scrutiny": "professionalism" in text or "scrutiny" in text or "disrespectful" in text,
        "exclusion_evidence": "exclusion" in text or "excluded" in text or "info shared with others" in text,
        "performance_review_issue": "performance review" in text or "poor emotional regulation" in text,
        "emotional_regulation_language": "emotional regulation" in text,
        "differential_treatment": "others but not you" in text or "shared with others" in text or "comparator" in text,
        "documents_present": bool(inventory) or "pdf" in text or "email" in text,
        "emails_present": "email" in text or any("mail" in str(item).lower() for item in inventory),
        "meeting_transcript": "transcript" in text or "meeting" in text or "fireflies" in text,
        "ohr_requested_items": bool(requested) or "requested items" in text,
        "attorney_packet_needed": "attorney" in text or "packet" in text or "review" in text,
        "written_followup_needed": "follow up" in text or "follow-up" in text or "clarification" in text,
        "ongoing_employment": not any(term in text for term in ["terminated", "fired", "discharged"]),
        "damages_claimed": "damages" in text or "harm" in text or "desiredoutcome" in text,
        "merit_increase_issue": "merit increase" in text,
        "emotional_distress": "emotional distress" in text or "medical reaction" in text or "doesn't feel supportive" in text,
        "expense_evidence": "amtrak" in text or "receipt" in text or "expense" in text,
        "role_change": "role dissolution" in text or "assistant role" in text or "role change" in text,
        "leave_or_medical_time": "medical appointment" in text or "leave" in text or "therapy" in text,
        "incident_dates_present": len(known_timeline) >= 2 or any(ch.isdigit() for ch in text),
        "eeoc_possible": "ada" in text or "eeoc" in text or "disability" in text,
        "witnesses_possible": "witness" in text or "speaker" in text or "meeting" in text,
        "privacy_sensitive": "medical" in text or "diagnosis" in text or "therapy" in text,
    }
    signals["timeline_present"] = len(known_timeline) >= 3
    signals["missing_core_ohr_items"] = bool(requested) and len(evidence_gap_list(case, signals | {"missing_core_ohr_items": False})) >= 3
    signals["unclear_jurisdiction"] = not signals["dc_work"]
    signals["missing_medical_support"] = not signals["medical_support"]
    signals["missing_accommodation_request"] = not signals["accommodation_requested"]
    signals["no_clear_adverse_action"] = not signals["adverse_action"]
    signals["weak_causation"] = signals["adverse_action"] and not signals["temporal_proximity"]
    signals["missing_performance_review"] = not signals["performance_review_issue"]
    signals["weak_disability_link"] = signals["performance_review_issue"] and not signals["emotional_regulation_language"]
    signals["no_ongoing_employment"] = not signals["ongoing_employment"]
    signals["unquantified_damages"] = not signals["damages_claimed"]
    signals["missing_incident_dates"] = not signals["incident_dates_present"]
    return signals


def score_strategy(strategy: Strategy, signals: dict[str, bool]) -> int:
    return min(100, sum(weight for signal, weight in strategy.signal_weights.items() if signals.get(signal)))


def likelihood_assessment(strategy: Strategy, score: int, signals: dict[str, bool]) -> dict[str, Any]:
    favorable = [signal for signal in strategy.success_factors if signals.get(signal)]
    risks = [signal for signal in strategy.risk_signals if signals.get(signal)]
    if score >= strategy.high_likelihood_score and len(favorable) >= 4 and len(risks) <= 2:
        label = "high_likelihood_of_success_candidate"
    elif score >= strategy.min_score and len(favorable) >= 3:
        label = "moderate_likelihood_candidate"
    else:
        label = "needs_more_facts"
    return {
        "successLikelihood": label,
        "likelihoodScore": score,
        "favorableFactors": favorable,
        "limitingFactors": risks,
        "likelihoodBoundary": (
            "Likelihood labels are strategic screening outputs for assigned-attorney review, "
            "not a guarantee, prediction, or final legal advice."
        ),
    }


def analyze_case(case: dict[str, Any]) -> dict[str, Any]:
    signals = detect_signals(case)
    strategies = []
    for strategy in STRATEGIES:
        score = score_strategy(strategy, signals)
        if score >= 35:
            if score >= strategy.min_score:
                support = "high_evidence_support"
            elif score >= max(45, strategy.min_score - 15):
                support = "medium_evidence_support"
            else:
                support = "needs_more_facts"
            strategies.append(
                {
                    "strategyId": strategy.strategy_id,
                    "name": strategy.name,
                    "supportLevel": support,
                    "score": score,
                    "sources": [OFFICIAL_SOURCES[key] for key in strategy.required_sources],
                    "nextSteps": list(strategy.next_steps),
                    "risks": list(strategy.risks),
                    "boundary": LEGAL_BOUNDARY,
                }
                | likelihood_assessment(strategy, score, signals)
            )
    strategies.sort(key=lambda item: (-item["score"], item["strategyId"]))
    evidence_gaps = evidence_gap_list(case, signals)
    return {
        "legalBoundary": LEGAL_BOUNDARY,
        "signals": {key: value for key, value in signals.items() if value},
        "evidenceGaps": evidence_gaps,
        "strategies": strategies,
        "highSupportStrategyCount": sum(1 for item in strategies if item["supportLevel"] == "high_evidence_support"),
        "highLikelihoodStrategyCount": sum(
            1 for item in strategies if item["successLikelihood"] == "high_likelihood_of_success_candidate"
        ),
    }


def evidence_gap_list(case: dict[str, Any], signals: dict[str, bool] | None = None) -> list[str]:
    signals = signals or detect_signals(case)
    requested = case.get("ohrRequestedItems") or []
    reconciliation = case.get("ohrEvidenceReconciliation") or []
    inventory_text = " ".join(str(item).lower() for item in case.get("evidenceInventory", []))
    gaps = []
    if not signals.get("dc_work"):
        gaps.append("Confirm Washington, DC work location, employer connection, and where the challenged conduct occurred.")
    if not signals.get("disability_disclosed"):
        gaps.append("Locate the earliest disability disclosure evidence, including 2024 disclosure records if available.")
    if not signals.get("accommodation_requested"):
        gaps.append("Locate the accommodation request, including the October 17, 2025 request referenced by OHR.")
    if not signals.get("medical_support"):
        gaps.append("Collect provider support and redact sensitive medical details not needed for attorney review.")
    if not signals.get("performance_review_issue"):
        gaps.append("Collect the 2025 performance review or excerpts, especially any emotional-regulation language.")
    if not signals.get("exclusion_evidence"):
        gaps.append("Collect communications showing information shared with others but not the client, if available.")
    if reconciliation:
        for item in reconciliation:
            status = item.get("status", "missing")
            if status == "missing":
                gaps.append(f"Missing OHR-requested item: {item.get('item', '')}.")
            elif status == "partial":
                gaps.append(f"Partially supported OHR-requested item needs attorney review: {item.get('item', '')}.")
    else:
        for requested_item in requested:
            item_text = str(requested_item).lower()
            keywords = [word for word in item_text.replace("-", " ").split() if len(word) > 4]
            if keywords and not any(keyword in inventory_text for keyword in keywords[:3]):
                gaps.append(f"Confirm whether this OHR-requested item has been collected: {requested_item}.")
    if not signals.get("damages_claimed"):
        gaps.append("Build a damages ledger covering compensation, leave, expenses, emotional distress, and career impact.")
    return gaps


def dp_reference_case() -> dict[str, Any]:
    template = Path(__file__).resolve().parents[1] / "templates" / "dp-case-file.json"
    return json.loads(template.read_text(encoding="utf-8"))


def generate_scenarios(limit: int = 120) -> list[dict[str, Any]]:
    disclosures = ["2024 disability disclosure", "same-day disability disclosure", "unclear disclosure", ""]
    requests = ["October 17, 2025 accommodation request", "oral accommodation request", "provider-supported request", ""]
    responses = ["approved accommodation with caveats", "partial approval", "delayed response", "denial", "inconsistent implementation"]
    adverse = ["performance review poor emotional regulation", "merit increase issue", "assistant role dissolution", "exclusion evidence", "no clear adverse action"]
    postures = ["OHR evidence request", "internal HR only", "EEOC timing screen", "attorney packet only"]
    scenarios = []
    for idx, combo in enumerate(product(disclosures, requests, responses, adverse, postures), start=1):
        disclosure, request, response, adverse_action, posture = combo
        case = {
            "scenarioId": f"scenario_{idx:03d}",
            "jurisdiction": "Washington, DC" if idx % 7 else "unclear remote/DC mixed",
            "forumPosture": posture,
            "knownTimeline": [
                {"date": "2025-04-25", "event": disclosure},
                {"date": "2025-10-17", "event": request},
                {"date": "2026-03-19", "event": response},
            ],
            "evidenceInventory": [
                "provider letter.pdf" if disclosure or request else "",
                "meeting transcript.pdf" if "approved" in response or "implementation" in response else "",
                "email thread.pdf" if idx % 2 else "",
            ],
            "ohrRequestedItems": [
                "2024 disability disclosure records",
                "October 17, 2025 accommodation request",
                "2025 performance review or excerpts citing poor emotional regulation",
                "communications or exclusion evidence",
                "assistant role dissolution evidence",
            ]
            if "OHR" in posture
            else [],
            "narrative": " ".join([disclosure, request, response, adverse_action, posture, "medical support employer knowledge attorney review damages"]),
            "desiredOutcome": "Prepare attorney-review strategy and evidence plan.",
        }
        case["evidenceInventory"] = [item for item in case["evidenceInventory"] if item]
        scenarios.append(case)
        if len(scenarios) >= limit:
            return scenarios
    return scenarios


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Analyze a DC employment case for attorney-review strategy candidates.")
    parser.add_argument("case_json", nargs="?", help="Path to case JSON. Defaults to templates/dp-case-file.json.")
    parser.add_argument("--scenarios", action="store_true", help="Run generated scenario analysis instead of one case.")
    parser.add_argument("--limit", type=int, default=120)
    args = parser.parse_args()

    if args.scenarios:
        output = [analyze_case(case) | {"scenarioId": case["scenarioId"]} for case in generate_scenarios(args.limit)]
    else:
        case = json.loads(Path(args.case_json).read_text(encoding="utf-8")) if args.case_json else dp_reference_case()
        output = analyze_case(case)
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
