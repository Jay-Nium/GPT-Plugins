from __future__ import annotations

import json
import sys
from pathlib import Path

from legal_strategy_engine import LEGAL_BOUNDARY, analyze_case


def _matter_name(case: dict) -> str:
    return case.get("matterName") or f"{case.get('clientName', '')} employment matter".strip() or "Employment matter"


def _timeline(case: dict) -> list[str]:
    timeline = case.get("knownTimeline") or case.get("timeline") or []
    lines = []
    for item in timeline:
        if isinstance(item, dict):
            date = item.get("date", "unknown date")
            event = item.get("event", "")
            source = item.get("source", "")
            suffix = f" Source: {source}" if source else ""
            lines.append(f"- {date}: {event}{suffix}")
        else:
            lines.append(f"- {item}")
    return lines or ["- Timeline requires client and attorney review."]


def _source_index(case: dict) -> list[str]:
    summaries = case.get("sourceSummaries") or []
    if not summaries:
        return ["- No source summaries available. Run source ingestion before packet generation."]

    lines = []
    for source in summaries:
        tags = ", ".join(source.get("tags", [])) or "no tags"
        dates = ", ".join(source.get("dates", [])) or "no dates detected"
        lines.append(
            f"- {source.get('relativePath') or source.get('file', '')}: "
            f"{source.get('pages', '?')} pages; category: {source.get('category', 'Uncategorized')}; "
            f"tags: {tags}; dates: {dates}"
        )
    return lines


def _ohr_reconciliation(case: dict) -> list[str]:
    reconciliation = case.get("ohrEvidenceReconciliation") or []
    if not reconciliation:
        return ["- No OHR evidence reconciliation available. Run source ingestion before packet generation."]

    lines = []
    for item in reconciliation:
        status = item.get("status", "missing")
        lines.append(f"- {item.get('item', '')}: {status}")
        matched = item.get("matchedSources") or []
        if matched:
            for source_path in matched:
                lines.append(f"  - Matched source: {source_path}")
        else:
            lines.append("  - Matched source: not detected in current DP source set")
        if item.get("reviewNote"):
            lines.append(f"  - Review note: {item['reviewNote']}")
    return lines


def main() -> int:
    if len(sys.argv) not in {2, 3}:
        print("Usage: generate_attorney_packet.py <case.json> [output.md]")
        return 2

    case = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    analysis = analyze_case(case)

    lines = [
        "# Attorney Review Packet",
        "",
        "## Boundary",
        "",
        LEGAL_BOUNDARY,
        "",
        "## Matter",
        "",
        f"- Matter: {_matter_name(case)}",
        f"- Client: {case.get('clientName', '')}",
        f"- Jurisdiction screen: {case.get('jurisdiction') or case.get('workLocation') or 'Washington, DC screening required'}",
        f"- Forum posture: {case.get('forumPosture', 'attorney review needed')}",
        "",
        "## Timeline",
        "",
        *_timeline(case),
        "",
        "## Source Index",
        "",
        *_source_index(case),
        "",
        "## OHR Evidence Reconciliation",
        "",
        *_ohr_reconciliation(case),
        "",
        "## Issue Signals",
        "",
        *([f"- {key}" for key in sorted(analysis["signals"])] or ["- needs_attorney_review"]),
        "",
        "## Evidence Gaps",
        "",
        *([f"- {gap}" for gap in analysis["evidenceGaps"]] or ["- No major evidence gaps detected by the local strategy engine."]),
        "",
        "## Strategy Candidates",
        "",
    ]

    for strategy in analysis["strategies"]:
        lines.extend(
            [
                f"### {strategy['name']}",
                "",
                f"- Support label: {strategy['supportLevel']}",
                f"- Evidence score: {strategy['score']}/100",
                f"- Attorney-review likelihood label: {strategy['successLikelihood']}",
                f"- Likelihood score: {strategy['likelihoodScore']}/100",
                f"- Favorable factors: {', '.join(strategy['favorableFactors']) or 'needs more facts'}",
                f"- Limiting factors: {', '.join(strategy['limitingFactors']) or 'none detected by local screen'}",
                "- Sources:",
                *[f"  - {source}" for source in strategy["sources"]],
                "- Next attorney-review steps:",
                *[f"  - {step}" for step in strategy["nextSteps"]],
                "- Risks:",
                *[f"  - {risk}" for risk in strategy["risks"]],
                "",
            ]
        )

    lines.extend(
        [
            "## Administrative Actions",
            "",
            "- Client-consented reminders, work items, local packet exports, and client-side notifications may be prepared.",
            "- Filing, employer contact, witness contact, demand letters, settlement offers, and final legal advice remain blocked in v1.",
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
