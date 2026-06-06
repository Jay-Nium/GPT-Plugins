from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


DEFAULT_STAKEHOLDERS = [
    "client support team",
    "attorney",
    "PR advisor",
    "coworkers",
    "community partners",
    "funders",
    "regulators",
    "organizational leaders",
    "media",
    "public",
]

SENSITIVE_FIELDS = [
    "protectedClassOrActivity",
    "witnesses",
    "documents",
    "damages",
    "narrative",
]


def load_json(path: str) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def as_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [item.strip() for item in value.split(",") if item.strip()]
    return []


def bullet_lines(value: Any, fallback: str) -> list[str]:
    items = as_list(value)
    if items:
        return [f"- {item}" for item in items]
    if isinstance(value, str) and value.strip():
        return [f"- {line.strip()}" for line in value.splitlines() if line.strip()]
    return [f"- {fallback}"]


def redacted_summary(intake: dict[str, Any], comms: dict[str, Any]) -> str:
    provided = str(comms.get("redactedPublicSummary", "")).strip()
    if provided:
        return provided

    matter_terms = []
    if intake.get("adverseAction"):
        matter_terms.append("employment treatment")
    if intake.get("wageIssue"):
        matter_terms.append("pay or wage concerns")
    if intake.get("protectedClassOrActivity"):
        matter_terms.append("protected workplace activity or status")

    issue_phrase = ", ".join(matter_terms) if matter_terms else "workplace concerns"
    return (
        f"The client reports {issue_phrase} connected to a Washington, DC employment matter. "
        "Specific allegations, medical details, witness identities, document details, damages, "
        "and privileged review notes are withheld from public-facing language pending attorney review."
    )


def release_status(comms: dict[str, Any]) -> str:
    consent = comms.get("clientConsentStatus", "not_requested")
    approval = comms.get("attorneyApprovalStatus", "not_reviewed")
    if consent == "client_consented" and approval == "attorney_approved":
        return "Approvals logged, but v1 still does not send, publish, or contact anyone."
    return "Not release-ready. Client consent and attorney approval are required, and v1 still has no outbound sending."


def sensitivity_notes(intake: dict[str, Any]) -> list[str]:
    notes = []
    for field in SENSITIVE_FIELDS:
        if intake.get(field):
            notes.append(f"Keep {field} details out of public-facing drafts unless attorney-approved.")
    return notes or ["No sensitive intake fields were detected by this script; attorney review is still required."]


def build_packet(intake: dict[str, Any], comms: dict[str, Any]) -> str:
    stakeholders = as_list(comms.get("stakeholders")) or DEFAULT_STAKEHOLDERS
    narrative = str(comms.get("narrativeFrame", "")).strip() or "Advocacy narrative pending client and attorney review."
    holding = str(comms.get("draftHoldingStatement", "")).strip() or "Draft holding statement not yet provided."
    questions = comms.get("anticipatedQuestions", "")
    risks = comms.get("riskFlags", "")
    approvals = comms.get("approvalLog", "")
    work_items = comms.get("workItems", "")

    lines = [
        "# PR Review Packet",
        "",
        "## Matter",
        "",
        f"- Client: {intake.get('clientName', '')}",
        f"- Employer: {intake.get('employerName', '')}",
        "- Jurisdiction: Washington, DC screening required",
        f"- Communications posture: {comms.get('communicationsPosture', 'advocacy narrative')}",
        f"- Primary audience: {comms.get('primaryAudience', 'all stakeholders')}",
        "",
        "## Review Status",
        "",
        f"- Client consent: {comms.get('clientConsentStatus', 'not_requested')}",
        f"- Attorney approval: {comms.get('attorneyApprovalStatus', 'not_reviewed')}",
        f"- Release status: {release_status(comms)}",
        "",
        "## Redacted Public Summary",
        "",
        redacted_summary(intake, comms),
        "",
        "## Stakeholder Map",
        "",
        *[f"- {stakeholder}" for stakeholder in stakeholders],
        "",
        "## Narrative Frame",
        "",
        narrative,
        "",
        "## Draft Holding Statement",
        "",
        "Draft only. Not approved for release, sending, posting, or publication in v1.",
        "",
        holding,
        "",
        "## Q&A Prep",
        "",
        *bullet_lines(questions, "No anticipated questions provided yet."),
        "",
        "## Risk Flags",
        "",
        "- Avoid defamation, retaliation escalation, privacy exposure, legal conclusions, and settlement positioning.",
        "- Do not contact media, employers, opposing parties, witnesses, agencies, courts, or the public through this plugin.",
        *bullet_lines(risks, "No additional risk flags provided yet."),
        "",
        "## Sensitive-Fact Redaction Notes",
        "",
        *[f"- {note}" for note in sensitivity_notes(intake)],
        "",
        "## Approval Log",
        "",
        *bullet_lines(approvals, "No approvals logged yet."),
        "",
        "## Administrative Work Items",
        "",
        *bullet_lines(work_items, "No communications work items provided yet."),
        "",
        "## Boundaries",
        "",
        "This packet is local-only and does not authorize publishing, media contact, employer contact, opposing-party contact, witness contact, settlement offers, demand letters, filings, or legal advice release.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    if len(sys.argv) not in {2, 3, 4}:
        print("Usage: generate_pr_review_packet.py <intake.json> [comms-intake.json] [output.md]")
        return 2

    intake = load_json(sys.argv[1])
    comms: dict[str, Any] = {}
    output_path: str | None = None

    if len(sys.argv) == 3:
        if sys.argv[2].lower().endswith(".json"):
            comms = load_json(sys.argv[2])
        else:
            output_path = sys.argv[2]
    elif len(sys.argv) == 4:
        comms = load_json(sys.argv[2])
        output_path = sys.argv[3]

    packet = build_packet(intake, comms)
    if output_path:
        Path(output_path).write_text(packet, encoding="utf-8")
    else:
        print(packet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

