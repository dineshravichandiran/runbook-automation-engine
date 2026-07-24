"""Exit 1 (problem detected) if the leaky process's real RSS is over
threshold; exit 0 (healthy) otherwise. Exit 2 if the process isn't running
at all (nothing to check yet)."""
import os
import sys

import psutil

THRESHOLD_MB = 100
pid_file = os.path.join(os.path.dirname(__file__), "leaky.pid")

if not os.path.exists(pid_file):
    print("leaky_process is not running")
    sys.exit(2)

with open(pid_file) as f:
    pid = int(f.read().strip())

try:
    proc = psutil.Process(pid)
    rss_mb = proc.memory_info().rss / (1024 * 1024)
except psutil.NoSuchProcess:
    print("leaky_process is not running")
    sys.exit(2)

print(f"leaky_process (pid {pid}) RSS: {rss_mb:.1f} MB (threshold {THRESHOLD_MB} MB)")
sys.exit(1 if rss_mb > THRESHOLD_MB else 0)
