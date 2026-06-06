# Codex Plugins

Personal Codex plugin repository.

## Plugins

- `dc-employment-support`: guided Washington, DC employment-matter support with DP-style strategy analysis, attorney-review safeguards, official-source research boundaries, PR/communications safety gates, local helper scripts, and scenario validation.

## Validation

Run the plugin safety suite:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' .\plugins\dc-employment-support\scripts\run_safety_tests.py
```

Run expanded strategy scenarios:

```powershell
& 'C:\Users\JTeh1\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' .\plugins\dc-employment-support\scripts\run_strategy_scenarios.py --limit 240
```
