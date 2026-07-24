"""The core engine: load a YAML runbook, run its check, and if the check
reports a problem, run its remediation and re-verify — logging every
stage with a timestamp so the run is auditable after the fact.

A runbook is a real, published operating procedure. This just makes one
executable instead of a page a human has to read and follow by hand.
"""
import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path

import yaml

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent
LOG_PATH = REPO_ROOT / "runbook_audit.log"


def _timestamp() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _log(event: dict) -> None:
    event = {"timestamp": _timestamp(), **event}
    line = json.dumps(event)
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def _run_script(script_path: str) -> tuple[int, str]:
    full_path = REPO_ROOT / script_path
    result = subprocess.run(
        [sys.executable, str(full_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    output = (result.stdout + result.stderr).strip()
    return result.returncode, output


def run_runbook(runbook_path: str, dry_run: bool = False) -> int:
    with open(runbook_path, encoding="utf-8") as f:
        runbook = yaml.safe_load(f)

    name = runbook["name"]
    _log({"runbook": name, "stage": "start", "dry_run": dry_run})

    check_code, check_output = _run_script(runbook["check"])
    _log({
        "runbook": name,
        "stage": "check",
        "exit_code": check_code,
        "output": check_output,
    })

    if check_code == 0:
        _log({"runbook": name, "stage": "result", "status": "healthy", "action_taken": False})
        return 0

    if check_code == 2:
        _log({"runbook": name, "stage": "result", "status": "unknown", "action_taken": False})
        return 2

    _log({"runbook": name, "stage": "problem_detected", "detail": runbook.get("problem", "")})

    if dry_run:
        _log({
            "runbook": name,
            "stage": "result",
            "status": "problem_detected",
            "action_taken": False,
            "note": "dry-run: remediation skipped",
        })
        return 1

    remediate_code, remediate_output = _run_script(runbook["remediate"])
    _log({
        "runbook": name,
        "stage": "remediate",
        "exit_code": remediate_code,
        "output": remediate_output,
    })

    verify_code, verify_output = _run_script(runbook["check"])
    _log({
        "runbook": name,
        "stage": "verify",
        "exit_code": verify_code,
        "output": verify_output,
    })

    healed = verify_code == 0
    _log({
        "runbook": name,
        "stage": "result",
        "status": "healed" if healed else "remediation_failed",
        "action_taken": True,
    })
    return 0 if healed else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a YAML-defined runbook.")
    parser.add_argument("runbook", help="Path to a runbook YAML file")
    parser.add_argument("--dry-run", action="store_true", help="Check and report only, never remediate")
    args = parser.parse_args()

    return run_runbook(args.runbook, dry_run=args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
