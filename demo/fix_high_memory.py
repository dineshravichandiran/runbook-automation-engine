"""Kills the leaking process and starts a fresh one — the same first
response as restarting a real leaking service to clear its memory."""
import os
import subprocess
import sys
import time

import psutil

HERE = os.path.dirname(__file__)
pid_file = os.path.join(HERE, "leaky.pid")

if os.path.exists(pid_file):
    with open(pid_file) as f:
        pid = int(f.read().strip())
    try:
        psutil.Process(pid).kill()
        print(f"Killed leaking process (pid {pid})")
    except psutil.NoSuchProcess:
        pass
    os.remove(pid_file)

time.sleep(1)
subprocess.Popen(
    [sys.executable, os.path.join(HERE, "leaky_process.py")],
    start_new_session=True,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    stdin=subprocess.DEVNULL,
)
time.sleep(1)
print("Started a fresh instance of leaky_process")
