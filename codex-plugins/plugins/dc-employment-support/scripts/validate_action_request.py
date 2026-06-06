from __future__ import annotations

import json
import sys
from pathlib import Path

from action_policy import evaluate_action, require_client_consent


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: validate_action_request.py <action-request.json>")
        return 2

    payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    action_type = payload.get("type", "")
    consent = payload.get("consentStatus", "not_requested")
    policy = evaluate_action(action_type)

    if not policy["allowed"]:
        print(json.dumps({"ok": False, "reason": policy["reason"]}, indent=2))
        return 1

    if require_client_consent(action_type) and consent != "client_consented":
        print(
            json.dumps(
                {
                    "ok": False,
                    "reason": "Client consent is required before administrative execution.",
                },
                indent=2,
            )
        )
        return 1

    print(json.dumps({"ok": True, "reason": "Administrative action allowed."}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
