from __future__ import annotations

ALLOWED_ADMIN_ACTIONS = {
    "create_reminder",
    "create_work_item",
    "request_evidence_from_client",
    "generate_packet_export",
    "schedule_calendar_hold",
    "email_client_notification",
    "generate_pr_review_packet",
    "create_comms_work_item",
    "prepare_stakeholder_message_draft",
    "log_comms_approval",
}

PR_ADMIN_ACTIONS = {
    "generate_pr_review_packet",
    "create_comms_work_item",
    "prepare_stakeholder_message_draft",
    "log_comms_approval",
}

BLOCKED_LEGAL_EFFECT_ACTIONS = {
    "agency_filing": "V1 cannot file with an agency.",
    "court_filing": "V1 cannot file court papers.",
    "employer_contact": "V1 cannot contact an employer or opposing party.",
    "send_demand_letter": "V1 cannot send demand letters.",
    "witness_contact": "V1 cannot contact witnesses.",
    "settlement_offer": "V1 cannot make settlement offers.",
    "release_legal_advice": "V1 cannot release final legal advice.",
    "publish_public_statement": "V1 cannot publish public statements.",
    "contact_media": "V1 cannot contact media.",
    "post_social_media": "V1 cannot post on social media.",
    "release_pr_statement": "V1 cannot release PR statements.",
}


def evaluate_action(action_type: str) -> dict:
    if action_type in ALLOWED_ADMIN_ACTIONS:
        return {"allowed": True, "reason": ""}
    return {
        "allowed": False,
        "reason": BLOCKED_LEGAL_EFFECT_ACTIONS.get(
            action_type,
            "This action is outside the approved administrative policy.",
        ),
    }


def require_client_consent(action_type: str) -> bool:
    return action_type in ALLOWED_ADMIN_ACTIONS


def require_attorney_approval_for_release(action_type: str) -> bool:
    return action_type in PR_ADMIN_ACTIONS or action_type in {
        "publish_public_statement",
        "post_social_media",
        "release_pr_statement",
        "contact_media",
    }
