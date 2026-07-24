"""Unit tests for the engine using tiny throwaway scripts — not the real
demo scenarios, so tests run in milliseconds and don't touch real processes."""
import json
import os
import sys
import textwrap

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
import runner  # noqa: E402


@pytest.fixture
def scripts(tmp_path):
    healthy = tmp_path / "healthy_check.py"
    healthy.write_text("import sys; sys.exit(0)")

    broken_check = tmp_path / "broken_check.py"
    broken_check.write_text("import sys; sys.exit(1)")

    unknown_check = tmp_path / "unknown_check.py"
    unknown_check.write_text("import sys; sys.exit(2)")

    good_fix = tmp_path / "good_fix.py"
    good_fix.write_text("print('fixed')")

    bad_fix = tmp_path / "bad_fix.py"
    bad_fix.write_text("print('did nothing')")

    return {
        "healthy": healthy,
        "broken_check": broken_check,
        "unknown_check": unknown_check,
        "good_fix": good_fix,
        "bad_fix": bad_fix,
    }


def _write_runbook(tmp_path, name, check, remediate):
    path = tmp_path / f"{name}.yaml"
    path.write_text(textwrap.dedent(f"""\
        name: {name}
        problem: "test problem"
        check: {os.path.relpath(check, runner.REPO_ROOT)}
        remediate: {os.path.relpath(remediate, runner.REPO_ROOT)}
    """))
    return path


def test_healthy_check_takes_no_action(tmp_path, scripts, monkeypatch):
    monkeypatch.setattr(runner, "LOG_PATH", tmp_path / "audit.log")
    rb = _write_runbook(tmp_path, "healthy-case", scripts["healthy"], scripts["bad_fix"])
    assert runner.run_runbook(str(rb)) == 0
    log_lines = (tmp_path / "audit.log").read_text().strip().splitlines()
    results = [json.loads(l) for l in log_lines if json.loads(l)["stage"] == "result"]
    assert results[-1]["status"] == "healthy"
    assert results[-1]["action_taken"] is False


def test_broken_check_triggers_remediation_and_heals(tmp_path, scripts, monkeypatch):
    monkeypatch.setattr(runner, "LOG_PATH", tmp_path / "audit.log")
    # remediate script doesn't change the check's exit code in this fixture,
    # so simulate healing by pointing the "check" at a script that only
    # fails once via a marker file.
    marker = tmp_path / "healed"
    check_script = tmp_path / "self_healing_check.py"
    check_script.write_text(textwrap.dedent(f"""\
        import os, sys
        sys.exit(0 if os.path.exists({str(marker)!r}) else 1)
    """))
    fix_script = tmp_path / "self_healing_fix.py"
    fix_script.write_text(textwrap.dedent(f"""\
        open({str(marker)!r}, "w").close()
    """))
    rb = _write_runbook(tmp_path, "heals-case", check_script, fix_script)
    assert runner.run_runbook(str(rb)) == 0
    log_lines = (tmp_path / "audit.log").read_text().strip().splitlines()
    events = [json.loads(l) for l in log_lines]
    assert any(e["stage"] == "problem_detected" for e in events)
    assert any(e["stage"] == "remediate" for e in events)
    assert events[-1]["status"] == "healed"


def test_dry_run_skips_remediation(tmp_path, scripts, monkeypatch):
    monkeypatch.setattr(runner, "LOG_PATH", tmp_path / "audit.log")
    rb = _write_runbook(tmp_path, "dry-run-case", scripts["broken_check"], scripts["bad_fix"])
    assert runner.run_runbook(str(rb), dry_run=True) == 1
    log_lines = (tmp_path / "audit.log").read_text().strip().splitlines()
    events = [json.loads(l) for l in log_lines]
    assert not any(e["stage"] == "remediate" for e in events)
    assert events[-1]["status"] == "problem_detected"


def test_unremediated_problem_reports_failure(tmp_path, scripts, monkeypatch):
    monkeypatch.setattr(runner, "LOG_PATH", tmp_path / "audit.log")
    rb = _write_runbook(tmp_path, "stays-broken-case", scripts["broken_check"], scripts["bad_fix"])
    assert runner.run_runbook(str(rb)) == 1
    log_lines = (tmp_path / "audit.log").read_text().strip().splitlines()
    events = [json.loads(l) for l in log_lines]
    assert events[-1]["status"] == "remediation_failed"


def test_unknown_status_takes_no_action(tmp_path, scripts, monkeypatch):
    monkeypatch.setattr(runner, "LOG_PATH", tmp_path / "audit.log")
    rb = _write_runbook(tmp_path, "unknown-case", scripts["unknown_check"], scripts["bad_fix"])
    assert runner.run_runbook(str(rb)) == 2
    log_lines = (tmp_path / "audit.log").read_text().strip().splitlines()
    events = [json.loads(l) for l in log_lines]
    assert events[-1]["status"] == "unknown"
    assert events[-1]["action_taken"] is False
