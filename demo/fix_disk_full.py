"""Deletes the oldest files first — the same triage order as real log
cleanup: reclaim space from the oldest, least-relevant data first."""
import os

HERE = os.path.dirname(__file__)
SCRATCH_DIR = os.path.join(HERE, "disk_scratch")

if os.path.isdir(SCRATCH_DIR):
    files = sorted(
        (os.path.join(SCRATCH_DIR, f) for f in os.listdir(SCRATCH_DIR)),
        key=os.path.getmtime,
    )
    for path in files:
        os.remove(path)
    print(f"Removed {len(files)} demo files from {SCRATCH_DIR}")
else:
    print(f"{SCRATCH_DIR} does not exist — nothing to clean")
