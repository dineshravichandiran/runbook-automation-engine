"""Writes real files into a scoped demo directory until it crosses a small
threshold — simulates disk pressure safely, never touching real system
disk space beyond this one folder."""
import os

HERE = os.path.dirname(__file__)
SCRATCH_DIR = os.path.join(HERE, "disk_scratch")
os.makedirs(SCRATCH_DIR, exist_ok=True)

for i in range(60):
    path = os.path.join(SCRATCH_DIR, f"log_chunk_{i:03d}.bin")
    with open(path, "wb") as f:
        f.write(os.urandom(1024 * 1024))  # 1MB per file, 60MB total

print(f"Wrote 60MB of demo files into {SCRATCH_DIR}")
