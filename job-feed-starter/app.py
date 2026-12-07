"""Minimal standard-library HTTP API for the job feed.

Run from this directory with: python app.py
"""
import json
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from jobfeed.feed import load, search

ROOT = Path(__file__).resolve().parent
JOBS = load(ROOT / "data" / "jobs.json")


def application(environ, start_response):
    if environ.get("REQUEST_METHOD") != "GET" or environ.get("PATH_INFO") != "/jobs":
        payload = {"error": "Not found"}
        status = "404 Not Found"
    else:
        params = parse_qs(environ.get("QUERY_STRING", ""))
        city = params.get("city", [None])[0]
        query = params.get("q", [None])[0]
        fresher_param = params.get("fresher_only", ["true"])[0].casefold()
        fresher_only = fresher_param not in {"0", "false", "no"}
        payload = search(JOBS, city=city, role_contains=query, fresher_only=fresher_only)
        status = "200 OK"

    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    start_response(status, [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Access-Control-Allow-Origin", "*"),
    ])
    return [body]


if __name__ == "__main__":
    print("Job feed API running at http://127.0.0.1:8000/jobs")
    make_server("0.0.0.0", 8000, application).serve_forever()
