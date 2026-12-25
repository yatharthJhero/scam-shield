"""A small load test for a server on THIS computer. It refuses any other address.

Start the API with a high limit first (see README), then: python load_test.py
"""

import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

import httpx

MESSAGES = [
    "Your KYC has expired. Account will be blocked today. Update: http://sbi-kyc-update.example/login",
    "Rs 500 debited from A/c XX1234 on 12-Jan. Not you? Call 1800 1234.",
    "Aapka selection ho gaya hai. Registration fee 1499 aaj hi bhejein.",
    "आपका बिजली कनेक्शन आज रात काट दिया जाएगा। तुरंत कॉल करें।",
    "Are we still meeting for lunch tomorrow? " * 100,
]
SECONDS = 10


def worker(client: httpx.Client, end: float) -> list[tuple[int, float]]:
    results = []
    while time.perf_counter() < end:
        began = time.perf_counter()
        text = MESSAGES[len(results) % len(MESSAGES)]
        status = client.post("/api/v1/analyze", json={"text": text}).status_code
        results.append((status, (time.perf_counter() - began) * 1000))
    return results


def main() -> None:
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    if urlsplit(base).hostname not in ("127.0.0.1", "localhost"):
        sys.exit("Only a server on this computer may be load tested.")
    print("users  requests/s  median ms  p95 ms  errors")
    for users in (1, 5, 20):
        with httpx.Client(base_url=base, timeout=30) as client, ThreadPoolExecutor(users) as pool:
            end = time.perf_counter() + SECONDS
            jobs = [pool.submit(worker, client, end) for _ in range(users)]
            results = [row for job in jobs for row in job.result()]
        times = sorted(ms for _, ms in results)
        errors = sum(status != 200 for status, _ in results)
        p95 = times[int(len(times) * 0.95)]
        print(
            f"{users:5}  {len(results) / SECONDS:10.0f}  {statistics.median(times):9.1f}  {p95:6.1f}  {errors:6}"
        )


if __name__ == "__main__":
    main()
