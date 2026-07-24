"""Restarts the toy service as a fresh background process — the same
first response as restarting a crashed service under systemd/supervisord."""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(__file__)
pid_file = os.path.join(HERE, "toy_service.pid")

if os.path.exists(pid_file):
    os.remove(pid_file)

subprocess.Popen(
    [sys.executable, os.path.join(HERE, "toy_service.py")],
    start_new_session=True,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    stdin=subprocess.DEVNULL,
)
time.sleep(1)
print("Restarted toy_service")
