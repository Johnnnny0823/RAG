"""Measure queue delay separately from worker execution on an isolated local API."""

import argparse
import json
import re
import secrets
from contextlib import ExitStack
from datetime import datetime
from math import ceil
from pathlib import Path
from statistics import median
from time import monotonic, sleep
from urllib.request import Request, urlopen

from scripts.benchmark_search_load import EXPECTED_DOCUMENT, REQUEST_BODY


def request(api, path, *, token=None, payload=None, method=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(
        f"{api}/api/v1{path}",
        data=json.dumps(payload).encode() if payload is not None else None,
        headers=headers,
        method=method,
    )
    with urlopen(req, timeout=15) as resp:
        return (resp.status, None if resp.status == 204 else json.load(resp))


def elapsed_ms(before, after):
    delta = datetime.fromisoformat(after) - datetime.fromisoformat(before)
    if delta.total_seconds() < 0:
        raise ValueError("Job timestamps are out of order")
    return round(delta.total_seconds() * 1000, 2)


def measure_burst(api, tokens):
    submitted = {}
    for position, token in enumerate(tokens, 1):
        status, job = request(api, "/search-jobs", token=token, payload=REQUEST_BODY)
        if status != 202:
            raise ValueError("The test job was not queued")
        submitted[job["id"]] = (token, position)
    pending = dict(submitted)
    observations = []
    deadline = monotonic() + 90
    while pending and monotonic() < deadline:
        for job_id, (token, position) in list(pending.items()):
            _, job = request(api, f"/search-jobs/{job_id}", token=token)
            if job["status"] in {"queued", "running"}:
                continue
            if job["status"] != "succeeded":
                raise ValueError(f"Test job did not succeed ({job['error_code']})")
            _, run = request(api, f"/search-runs/{job['run_id']}", token=token)
            if not any(
                (row["document_stage"], row["publication_no"]) == EXPECTED_DOCUMENT
                for row in run["items"]
            ):
                raise ValueError("Test job is missing the known official publication")
            observations.append(
                {
                    "position": position,
                    "queue_ms": elapsed_ms(job["created_at"], job["started_at"]),
                    "worker_ms": elapsed_ms(job["started_at"], job["finished_at"]),
                    "total_ms": elapsed_ms(job["created_at"], job["finished_at"]),
                }
            )
            del pending[job_id]
        if pending:
            sleep(0.25)
    if pending:
        raise TimeoutError(
            f"{len(pending)} jobs did not finish within the observation window"
        )
    return sorted(observations, key=lambda row: row["position"])


def benchmark(api, repeats):
    if not re.fullmatch(r"http://127\.0\.0\.1:[0-9]{1,5}", api):
        raise ValueError("Use the loopback address of an isolated test API")
    tokens = []
    with ExitStack() as cleanup:
        for _ in range(4):
            password = secrets.token_urlsafe(24)
            body = {
                "email": f"queue-{secrets.token_hex(12)}@example.invalid",
                "password": password,
            }
            request(api, "/auth/register", payload=body)
            _, auth = request(api, "/auth/login", payload=body)
            token = auth["access_token"]
            tokens.append(token)
            cleanup.callback(
                request,
                api,
                "/me",
                method="DELETE",
                token=token,
                payload={"password": password},
            )
        measure_burst(api, tokens[:1])
        result = {}
        for count in (1, 4):
            rows = [
                row
                for _ in range(repeats)
                for row in measure_burst(api, tokens[:count])
            ]
            stats = {}
            for field in ("queue_ms", "worker_ms", "total_ms"):
                samples = sorted(row[field] for row in rows)
                stats[field] = {
                    "p50": median(samples),
                    "p95": samples[ceil(0.95 * len(samples)) - 1],
                }
            result[str(count)] = {"runs": rows, "summary": stats}
        return {"public_query": REQUEST_BODY, "bursts": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", required=True)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.repeats <= 10 or args.output.exists():
        parser.error("Use 1 to 10 repeats and a new output path")
    result = benchmark(args.api, args.repeats)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(f"Measured isolated queue delays in {args.output}")


if __name__ == "__main__":
    main()
