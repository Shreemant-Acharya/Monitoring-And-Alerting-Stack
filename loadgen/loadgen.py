"""Sends a steady mix of traffic to the demo app so dashboards have data."""
import os
import random
import time
import urllib.error
import urllib.request

TARGET = os.environ.get("TARGET", "http://demo-app:5000")
PATHS = ["/"] * 6 + ["/slow"] * 2 + ["/error"] * 2 + ["/healthz"]

while True:
    path = random.choice(PATHS)
    try:
        urllib.request.urlopen(TARGET + path, timeout=5).read()
    except urllib.error.HTTPError:
        pass  # 5xx from /error is expected
    except Exception as exc:  # app down, etc.
        print(f"request failed: {exc}", flush=True)
    time.sleep(random.uniform(0.05, 0.3))
