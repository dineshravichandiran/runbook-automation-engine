# Runbook Automation Engine

Most operational runbooks are a wiki page: a human reads it during an incident, follows the steps by hand, and hopes they didn't skip one under pressure. This turns that page into code — a YAML file that names a **check**, a **remediate**, and lets the engine **verify** the fix actually worked, with every stage logged to a timestamped audit trail.

This is the shape of the runbooks I've written and relied on in production, made executable.

## How it works

A runbook is three lines of YAML:

```yaml
name: high-memory
problem: "Process RSS has crossed the safe threshold — likely a memory leak."
check: demo/check_high_memory.py
remediate: demo/fix_high_memory.py
```

The engine (`engine/runner.py`):
1. Runs `check`. Exit `0` = healthy, nothing happens. Exit `2` = unknown/can't determine, nothing happens (never guess). Exit `1` = problem confirmed.
2. If a problem is confirmed and it's not a dry run, runs `remediate`.
3. Re-runs `check` to **verify** the remediation actually worked — a fix script that doesn't fix anything is caught, not assumed to have succeeded.
4. Every stage (`start`, `check`, `problem_detected`, `remediate`, `verify`, `result`) is written as a JSON line to `runbook_audit.log`, so a run can be reconstructed after the fact.

```bash
python engine/runner.py runbooks/high-memory.yaml
python engine/runner.py runbooks/disk-full.yaml --dry-run   # report only, never remediate
```

## The three included scenarios

Each has a real, misbehaving demo process behind it — not a simulated flag:

| Runbook | What actually happens |
|---|---|
| `high-memory` | `demo/leaky_process.py` allocates real memory forever. The check reads real RSS via `psutil`. The fix kills and restarts the process. |
| `disk-full` | `demo/fill_disk.py` writes real files into a scoped scratch directory. The check sums real file sizes on disk. The fix deletes oldest-first. |
| `service-down` | `demo/toy_service.py` is a real HTTP server on `127.0.0.1:8099`. The check makes a real socket request. The fix restarts the process. |

## Verify it yourself

```bash
pip install -r requirements.txt

# start the toy service, then break it
python demo/toy_service.py &
python demo/break_service.py
python engine/runner.py runbooks/service-down.yaml   # detects it's down, restarts it, verifies it's back
```

## Design choices

- **Exit codes carry meaning, not just pass/fail.** `2` (unknown) is a distinct outcome from `0` (healthy) — a check that can't get a clear read should never trigger remediation.
- **Verify after remediate, always.** A remediation script that silently no-ops is a real failure mode; re-running the check is what catches it, matching `tests/test_runner.py::test_unremediated_problem_reports_failure`.
- **Dry-run exists because you don't always want an engine touching production on its first day.** `--dry-run` reports exactly what would have happened without acting.
- **JSON-lines logging**, not free-text — every event is `grep`/`jq`-able and can be shipped straight into whatever log pipeline is already in place.

## Tests

```bash
pip install -r requirements.txt pytest
pytest tests/
```

5 tests covering: healthy (no action), detects-and-heals, dry-run (no action), remediation-fails-and-is-reported, and unknown-status (no action).

## Stack

Python, PyYAML, psutil, pytest. No external services, no cloud dependency — runs anywhere Python runs.
