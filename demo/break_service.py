"""Kills the toy service by pid, simulating an actual crash."""
import os

import psutil

HERE = os.path.dirname(__file__)
pid_file = os.path.join(HERE, "toy_service.pid")

if os.path.exists(pid_file):
    with open(pid_file) as f:
        pid = int(f.read().strip())
    try:
        psutil.Process(pid).kill()
        print(f"Killed toy_service (pid {pid})")
    except psutil.NoSuchProcess:
        print("toy_service already dead")
    os.remove(pid_file)
else:
    print("No toy_service.pid found — is it running?")
