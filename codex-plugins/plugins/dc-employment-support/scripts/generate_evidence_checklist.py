from __future__ import annotations

import json
import sys
from pathlib import Path


SECTIONS = {
    "Accommodation Implementation": [
        "provider accommodation letter",
        "employer approval or denial",
        "follow-up meeting transcript",
        "written implementation terms",
        "examples of accommodations working or failing",
    ],
    "Retaliation And Adverse Action": [
        "performance reviews",
        "discipline or warning records",
        "merit increase decisions",
        "role or responsibility changes",
        "exclusion from meetings, tools, or information",
    ],
    "Mission-Core Nonprofit Role Governance": [
        "current bylaws and amendments",
        "articles, officer list, committee charters, or delegated-authority records",
        "mission statements, strategic plans, annual reports, and grant narratives",
        "eliminated, revised, interim, and replacement role descriptions",
        "side-by-side comparison of duties, budget lines, reporting lines, and decision authority",
        "board or committee minutes, written consents, budget approvals, and governance-review records",
    ],
    "Pay Records": ["pay stubs", "time records", "schedules", "tip records", "final paycheck records"],
    "Communications": ["emails", "texts", "chat messages", "meeting notes"],
    "Policies": ["handbook", "discipline policies", "leave policies", "accommodation policies"],
    "Medical Or Accommodation": ["restriction notes", "accommodation requests", "leave approvals", "appointment access records"],
    "Witness Information": ["names", "roles", "contact details", "what each witness observed"],
    "Other": ["termination notice", "performance reviews", "job description", "offer letter"],
}


def source_lookup(case: dict) -> dict[str, dict]:
    return {
        source.get("relativePath") or source.get("file", ""): source
        for source in case.get("sourceSummaries", [])
    }


def status_marker(status: str) -> str:
    return {
        "collected": "[x]",
        "partial": "[~]",
        "missing": "[ ]",
    }.get(status, "[ ]")


def reconciliation_lines(case: dict) -> list[str]:
    reconciliation = case.get("ohrEvidenceReconciliation") or []
    if not reconciliation:
        return []

    lookup = source_lookup(case)
    lines = ["## OHR Evidence Reconciliation", ""]
    for item in reconciliation:
        status = item.get("status", "missing")
        lines.append(f"- {status_marker(status)} {item.get('item', '')} - {status}")
        matched = item.get("matchedSources") or []
        if matched:
            for source_path in matched:
                source = lookup.get(source_path, {})
                tags = ", ".join(source.get("tags", [])) or "no tags"
                category = source.get("category", "Uncategorized")
                lines.append(f"  - Source: {source_path} ({category}; {tags})")
        else:
            lines.append("  - Source: not detected in current source set")
        if item.get("reviewNote"):
            lines.append(f"  - Review note: {item['reviewNote']}")
    lines.append("")
    lines.append("Legend: [x] collected, [~] partial/attorney review needed, [ ] missing.")
    lines.append("")
    return lines


def source_index_lines(case: dict) -> list[str]:
    summaries = case.get("sourceSummaries") or []
    if not summaries:
        return []

    lines = ["## Source Index", ""]
    for source in summaries:
        tags = ", ".join(source.get("tags", [])) or "no tags"
        dates = ", ".join(source.get("dates", [])) or "no dates detected"
        lines.append(
            f"- {source.get('relativePath') or source.get('file', '')}: "
            f"{source.get('pages', '?')} pages; {source.get('category', 'Uncategorized')}; tags: {tags}; dates: {dates}"
        )
    lines.append("")
    return lines


def main() -> int:
    if len(sys.argv) not in {2, 3}:
        print("Usage: generate_evidence_checklist.py <intake.json> [output.md]")
        return 2

    intake = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    lines = [
        "# Evidence Checklist",
        "",
        f"Client: {intake.get('clientName', '')}",
        f"Employer: {intake.get('employerName') or intake.get('matterName', '')}",
        "",
    ]

    lines.extend(reconciliation_lines(intake))
    lines.extend(source_index_lines(intake))

    for title, items in SECTIONS.items():
        lines.append(f"## {title}")
        lines.extend(f"- [ ] {item}" for item in items)
        lines.append("")

    requested = intake.get("ohrRequestedItems") or []
    if requested:
        reconciled_items = {item.get("item") for item in intake.get("ohrEvidenceReconciliation", [])}
        remaining_items = [item for item in requested if item not in reconciled_items]
    else:
        remaining_items = []

    if remaining_items:
        lines.append("## Case-Specific OHR Request")
        for item in requested:
            if item in remaining_items:
                lines.append(f"- [ ] {item}")
        lines.append("")

    lines.extend(
        [
            "## Redaction Reminder",
            "",
            "Review for unrelated medical, financial, family, third-party, privileged, or highly sensitive information before sharing.",
            "Do not contact governance participants, current employees, witnesses, agencies, funders, donors, media, or public stakeholders through this checklist.",
            "",
        ]
    )

    output = "\n".join(lines)
    if len(sys.argv) == 3:
        Path(sys.argv[2]).write_text(output, encoding="utf-8")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
