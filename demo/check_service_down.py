"""Exit 1 if a real HTTP GET to the toy service fails or times out."""
import sys
import urllib.request

URL = "http://127.0.0.1:8099/"

try:
    with urllib.request.urlopen(URL, timeout=2) as resp:
        body = resp.read().strip()
        if resp.status == 200 and body == b"ok":
            print(f"{URL} responded 200 ok")
            sys.exit(0)
        print(f"{URL} responded unexpectedly: {resp.status} {body!r}")
        sys.exit(1)
except Exception as exc:
    print(f"{URL} unreachable: {exc}")
    sys.exit(1)
