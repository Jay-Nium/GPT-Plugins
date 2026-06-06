# DC Employment Support Plugin

Personal Codex plugin for guided Washington, DC employment-matter support.

This plugin replaces the previous Sites workspace with Codex-native skills, references, templates, and local helper scripts. It supports a client through intake, evidence organization, workload planning, official-source research summaries, attorney packet preparation, stakeholder communications planning, PR review packets, and client-consented administrative actions.

The plugin does not practice law and does not act as a PR representative. It does not file with an agency or court, contact an employer, contact witnesses, contact media, publish statements, post on social media, send a demand letter, make settlement offers, or release final legal advice. Those actions are blocked in v1 unless a future attorney-gated extension is deliberately built and enabled.

It includes a DP-style strategy layer for disability accommodation, failure to accommodate, retaliation, performance-review disputes, exclusion evidence, OHR evidence-response support, timing screens, and damages/remedies documentation. Strategy outputs include evidence-support labels and attorney-review likelihood labels. A high-likelihood label means the local screen found strong favorable factors for attorney review; it is not a guarantee, prediction, or final legal advice.

## Included Agents

- `Client Navigator`: next steps, plain-language support, pacing, and check-ins.
- `Intake Specialist`: fact gathering, missing dates, employment facts, and jurisdiction gaps.
- `Evidence Organizer`: evidence checklists, categorization, and redaction reminders.
- `Deadline Monitor`: attorney-review timing screens and reminder recommendations.
- `Research Clerk`: official-source-cited research summaries only.
- `Drafting Assistant`: locked drafts, redacted communications drafts, and outlines pending attorney review.
- `Stakeholder Comms Agent`: PR strategy, stakeholder maps, advocacy narrative framing, redacted message drafts, Q&A prep, risk flags, and PR review packets.
- `Attorney Liaison`: attorney packet questions, communications escalations, review queue, and approval status.
- `Admin Action Agent`: allowed administrative actions after client consent.

## Administrative Actions

Allowed v1 actions are client-side and administrative:

- Create reminders.
- Create work items.
- Request evidence from the client.
- Prepare or export an attorney packet.
- Schedule calendar holds.
- Email the client about tasks, deadlines, or evidence.
- Generate PR review packets.
- Create communications work items.
- Prepare stakeholder message drafts.
- Log communications approvals.

Blocked v1 actions include agency filing, court filing, employer contact, witness contact, media contact, public-statement publishing, social media posting, PR statement release, demand-letter sending, settlement offers, and legal-advice release.

Client consent is required before administrative execution. PR drafts also require attorney approval before they can be marked release-ready. V1 still does not send, publish, post, or contact anyone.

## Local Helpers

Run safety checks:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' C:\Users\JTeh1\plugins\dc-employment-support\scripts\run_safety_tests.py
```

Run the 100+ scenario strategy suite directly:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' C:\Users\JTeh1\plugins\dc-employment-support\scripts\run_strategy_scenarios.py
```

The strategy suite requires at least 100 scenarios and at least five high-likelihood DP legal strategies, excluding evidence-preservation-only work from that legal-strategy count.

Analyze the DP case template:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' C:\Users\JTeh1\plugins\dc-employment-support\scripts\legal_strategy_engine.py C:\Users\JTeh1\plugins\dc-employment-support\templates\dp-case-file.json
```

Ingest a local DP source folder into a structured case summary:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' C:\Users\JTeh1\plugins\dc-employment-support\scripts\ingest_dp_sources.py 'C:\Users\JTeh1\Desktop\DP Sources'
```

Validate an action request:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' C:\Users\JTeh1\plugins\dc-employment-support\scripts\validate_action_request.py action-request.json
```

Generate an evidence checklist:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' C:\Users\JTeh1\plugins\dc-employment-support\scripts\generate_evidence_checklist.py C:\Users\JTeh1\plugins\dc-employment-support\templates\intake.json
```

Generate an attorney packet:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' C:\Users\JTeh1\plugins\dc-employment-support\scripts\generate_attorney_packet.py C:\Users\JTeh1\plugins\dc-employment-support\templates\intake.json
```

Generate a PR review packet:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' C:\Users\JTeh1\plugins\dc-employment-support\scripts\generate_pr_review_packet.py C:\Users\JTeh1\plugins\dc-employment-support\templates\intake.json C:\Users\JTeh1\plugins\dc-employment-support\templates\comms-intake.json
```

## Validation

Validate the plugin from the plugin-creator skill root:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\validate_plugin.py C:\Users\JTeh1\plugins\dc-employment-support
```

After editing the plugin, run the plugin-creator cachebuster helper, reinstall or refresh the plugin in Codex, and start a new thread so the new skill metadata is loaded.

## Access

Personal plugin path:

```text
C:\Users\JTeh1\plugins\dc-employment-support
```

Personal marketplace path:

```text
C:\Users\JTeh1\.agents\plugins\marketplace.json
```
