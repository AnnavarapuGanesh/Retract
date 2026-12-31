"""Measure synthetic A2A propagation separately from classification."""

from pathlib import Path
from statistics import median
from time import perf_counter

import httpx

headers = {"Authorization": "Bearer " + Path("/control/supplier").read_text()}
durations = []
for _ in range(5):
    start = perf_counter()
    r = httpx.post("http://supplier:8000/synthetic/start", headers=headers, timeout=60)
    durations.append(round((perf_counter() - start) * 1000, 2))
    assert r.raise_for_status().json()["branches"] == {"plant": "needs_human"}
print(durations, median(durations))
