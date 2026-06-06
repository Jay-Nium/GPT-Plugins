# Action Policy

Allowed administrative actions:

- create_reminder
- create_work_item
- request_evidence_from_client
- generate_packet_export
- schedule_calendar_hold
- email_client_notification
- generate_pr_review_packet
- create_comms_work_item
- prepare_stakeholder_message_draft
- log_comms_approval

Blocked legal-effect and public-effect actions:

- agency_filing
- court_filing
- employer_contact
- send_demand_letter
- witness_contact
- settlement_offer
- release_legal_advice
- publish_public_statement
- contact_media
- post_social_media
- release_pr_statement

Client consent is required before any administrative action is treated as approved. PR and stakeholder communications work remains local-only in v1. Attorney approval is required before a PR draft can be marked release-ready, but v1 still does not send, publish, post, or contact anyone.
