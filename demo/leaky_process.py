"""A genuinely leaking background process — allocates real memory forever,
so the memory check in this demo is measuring an actual RSS value, not a
simulated flag."""
import os
import time

_blocks = []
pid_file = os.path.join(os.path.dirname(__file__), "leaky.pid")
with open(pid_file, "w") as f:
    f.write(str(os.getpid()))

while True:
    _blocks.append(bytearray(5 * 1024 * 1024))  # 5MB/sec
    time.sleep(1)
