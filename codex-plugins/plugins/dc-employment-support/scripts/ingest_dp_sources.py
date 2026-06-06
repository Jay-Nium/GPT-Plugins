from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    from pypdf import PdfReader
except Exception:  # pragma: no cover - handled at runtime
    PdfReader = None


KEYWORDS = {
    "disability_disclosure": ["disability disclosure", "diagnosis", "ada", "disability"],
    "accommodation_request": ["accommodation request", "reasonable accommodation", "accommodating"],
    "medical_support": ["treating", "therapy", "medical", "psychotherapy", "provider"],
    "ohr": ["office of human rights", "ohr", "dchra"],
    "retaliation": ["retaliation", "protected activity", "complaint"],
    "performance_review": ["performance review", "poor emotional regulation", "merit increase"],
    "exclusion": ["exclusion", "excluded", "shared with others but not you"],
    "role_change": ["assistant role", "role dissolution", "role change"],
    "implementation_dispute": ["approved already", "when feasible", "operationally practical", "caveat", "access to the notes", "self regulate"],
    "interactive_process_issue": ["follow-up meeting", "clarifying questions", "reasonable accommodations needs", "additional time"],
    "unclear_accommodation_terms": ["when feasible", "operationally practical", "if there is space", "case by case"],
    "employer_knowledge": ["andre", "dance place", "leadership", "manager", "hr"],
    "adverse_action": ["performance review", "merit increase", "role dissolution", "excluded", "professionalism"],
    "emotional_distress": ["doesn't feel supportive", "medical reaction", "self regulate", "this is tough"],
    "meeting_transcript": ["speaker", "meeting title", "transcribed by", "fireflies"],
    "expense": ["amtrak", "receipt", "travel", "expense"],
}

OHR_REQUESTED_ITEMS = [
    {
        "item": "2024 disability disclosure records",
        "required_tags": ["disability_disclosure"],
        "search_terms": ["2024 disability disclosure", "disability disclosure", "diagnosis", "ada", "disability"],
    },
    {
        "item": "October 17, 2025 accommodation request",
        "required_tags": ["accommodation_request"],
        "search_terms": ["october 17", "10/17", "accommodation request", "reasonable accommodation"],
    },
    {
        "item": "mediation attempt records",
        "required_tags": [],
        "search_terms": ["mediation", "mediate", "settlement conference"],
    },
    {
        "item": "related accommodation communications",
        "required_tags": ["accommodation_request", "implementation_dispute", "interactive_process_issue"],
        "search_terms": ["accommodation", "follow-up meeting", "approved already", "additional time", "meeting notes"],
    },
    {
        "item": "2025 performance review or excerpts citing poor emotional regulation",
        "required_tags": ["performance_review"],
        "search_terms": ["2025 performance review", "performance review", "poor emotional regulation", "emotional regulation"],
    },
    {
        "item": "communications or exclusion evidence",
        "required_tags": ["exclusion"],
        "search_terms": ["exclusion", "excluded", "shared with others but not you", "communications"],
    },
    {
        "item": "assistant role dissolution evidence",
        "required_tags": ["role_change"],
        "search_terms": ["assistant role", "role dissolution", "role change"],
    },
]


def extract_text(path: Path) -> str:
    if PdfReader is None:
        raise RuntimeError("pypdf is required to ingest PDF sources.")
    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_dates(text: str) -> list[str]:
    patterns = [
        r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",
        r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b",
        r"\b\d{1,2}(?:st|nd|rd|th)\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*,\s+\d{4}\b",
    ]
    dates = []
    for pattern in patterns:
        dates.extend(re.findall(pattern, text, flags=re.IGNORECASE))
    seen = set()
    ordered = []
    for date in dates:
        key = date.lower()
        if key not in seen:
            seen.add(key)
            ordered.append(date)
    return ordered[:12]


def tag_text(text: str) -> list[str]:
    lower = text.lower()
    tags = []
    for tag, keywords in KEYWORDS.items():
        if any(keyword in lower for keyword in keywords):
            tags.append(tag)
    return tags


def source_category(path: Path, folder: Path) -> str:
    rel = path.relative_to(folder)
    return rel.parts[0] if len(rel.parts) > 1 else "Uncategorized"


def issue_tags_for_requested_item(item: str) -> list[str]:
    for request in OHR_REQUESTED_ITEMS:
        if request["item"] == item:
            return request["required_tags"]
    return []


def reconcile_ohr_requests(sources: list[dict]) -> list[dict]:
    reconciled = []
    for request in OHR_REQUESTED_ITEMS:
        matched_sources = []
        for source in sources:
            haystack = " ".join(
                [
                    source.get("relativePath", ""),
                    source.get("file", ""),
                    " ".join(source.get("tags", [])),
                    source.get("excerpt", ""),
                ]
            ).lower()
            term_match = any(term in haystack for term in request["search_terms"])
            tag_match = any(tag in source.get("tags", []) for tag in request["required_tags"])
            if term_match or tag_match:
                matched_sources.append(source["relativePath"])

        if matched_sources:
            status = "collected" if len(matched_sources) >= 2 or request["required_tags"] else "partial"
        else:
            status = "missing"

        reconciled.append(
            {
                "item": request["item"],
                "status": status,
                "matchedSources": matched_sources,
                "issueTags": request["required_tags"],
                "reviewNote": (
                    "Attorney review should confirm this mapping and whether the source fully satisfies OHR's request."
                    if matched_sources
                    else "No matching source was detected; ask client/attorney whether this item exists elsewhere."
                ),
            }
        )
    return reconciled


def summarize_folder(folder: Path) -> dict:
    files = sorted(folder.rglob("*.pdf"))
    sources = []
    all_tags = set()
    timeline = []
    for path in files:
        text = extract_text(path)
        tags = tag_text(text)
        all_tags.update(tags)
        dates = extract_dates(text)
        sources.append(
            {
                "file": path.name,
                "relativePath": str(path.relative_to(folder)),
                "category": source_category(path, folder),
                "pages": len(PdfReader(str(path)).pages),
                "characters": len(text),
                "tags": tags,
                "dates": dates,
                "excerpt": " ".join(text.split())[:700],
            }
        )
        for date in dates[:2]:
            timeline.append(
                {
                    "date": date,
                    "event": f"Date found in {path.name}",
                    "source": str(path.relative_to(folder)),
                    "sourceCategory": source_category(path, folder),
                }
            )

    ohr_reconciliation = reconcile_ohr_requests(sources)

    return {
        "clientName": "Tariq O'Meally" if any("tariq" in source["excerpt"].lower() for source in sources) else "",
        "matterName": "DP disability accommodation and retaliation support",
        "jurisdiction": "Washington, DC",
        "forumPosture": "OHR intake/evidence support" if "ohr" in all_tags else "attorney review needed",
        "claimFocus": sorted(all_tags),
        "narrative": " ".join(sorted(all_tags)) + " attorney review damages OHR evidence request disability accommodation retaliation",
        "knownTimeline": timeline,
        "evidenceInventory": [source["relativePath"] for source in sources],
        "sourceSummaries": sources,
        "ohrRequestedItems": [item["item"] for item in OHR_REQUESTED_ITEMS],
        "ohrEvidenceReconciliation": ohr_reconciliation,
        "desiredOutcome": "Prepare an attorney-reviewable OHR support packet, preserve claims, and identify strategic options.",
    }


def main() -> int:
    if len(sys.argv) not in {2, 3}:
        print("Usage: ingest_dp_sources.py <pdf-folder> [output-case.json]")
        return 2
    folder = Path(sys.argv[1])
    if not folder.exists() or not folder.is_dir():
        print(f"Folder not found: {folder}")
        return 2
    output = summarize_folder(folder)
    rendered = json.dumps(output, indent=2, ensure_ascii=False)
    if len(sys.argv) == 3:
        Path(sys.argv[2]).write_text(rendered, encoding="utf-8")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
