"""Exit 1 if the demo scratch directory's real size is over threshold."""
import os
import sys

THRESHOLD_MB = 50
HERE = os.path.dirname(__file__)
SCRATCH_DIR = os.path.join(HERE, "disk_scratch")

if not os.path.isdir(SCRATCH_DIR):
    print(f"{SCRATCH_DIR} does not exist yet — 0 MB used")
    sys.exit(0)

total_bytes = sum(
    os.path.getsize(os.path.join(SCRATCH_DIR, f))
    for f in os.listdir(SCRATCH_DIR)
    if os.path.isfile(os.path.join(SCRATCH_DIR, f))
)
total_mb = total_bytes / (1024 * 1024)

print(f"demo scratch dir usage: {total_mb:.1f} MB (threshold {THRESHOLD_MB} MB)")
sys.exit(1 if total_mb > THRESHOLD_MB else 0)
