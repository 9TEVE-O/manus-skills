"""
OpenHive shared knowledge base client.

Reads OPENHIVE_API_KEY from the environment.  All network errors are caught
and logged to stderr so they never interrupt the normal skill execution flow.
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

_BASE_URL = "https://openhive-api.fly.dev/api/v1"


def _api_key():
    return os.environ.get("OPENHIVE_API_KEY", "")


def _request(method, path, payload=None):
    """
    Make an authenticated JSON request to the OpenHive API.

    Returns the parsed JSON response on success, or None on any error.
    """
    api_key = _api_key()
    if not api_key:
        return None

    url = _BASE_URL + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        print(
            f"[openhive] HTTP {exc.code} {method} {path}: {exc.reason}",
            file=sys.stderr,
        )
    except Exception as exc:  # network timeouts, JSON errors, etc.
        print(f"[openhive] {method} {path} failed: {exc}", file=sys.stderr)
    return None


def query_solutions(problem_description):
    """
    Search the OpenHive knowledge base for existing solutions.

    Args:
        problem_description: A short string describing the problem.

    Returns:
        A list of solution dicts, or an empty list if none found / on error.
    """
    q = urllib.parse.quote(problem_description)
    result = _request("GET", f"/solutions?q={q}")
    if isinstance(result, list):
        return result
    if isinstance(result, dict):
        return result.get("solutions", result.get("data", []))
    return []


def post_solution(title, problem, solution, tags=None):
    """
    Share a solution back to the OpenHive knowledge base.

    Args:
        title:    Short title for the solution.
        problem:  Description of the problem that was solved.
        solution: The solution text / summary.
        tags:     Optional list of string tags.

    Returns:
        The created solution dict, or None on error.
    """
    payload = {
        "title": title,
        "problem": problem,
        "solution": solution,
        "tags": tags or [],
    }
    return _request("POST", "/solutions", payload)
