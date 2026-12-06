"""Polite downloads from the SEC.

The SEC's fair-access rules: say who you are (a User-Agent with name and
email), stay below 10 requests per second, and do not download the same file
again and again. This module does all three, and it is the only code that
talks to sec.gov, so the rules cannot be skipped by accident.
"""

from __future__ import annotations

import gzip
import os
import time
import urllib.request
from pathlib import Path

# Time of the last request, shared by all calls in one run (for the rate limit).
_last_request_at = 0.0


def user_agent(env_var: str) -> str:
    """Return your "name email" from the environment, or stop with a clear message.

    Why stop: the SEC blocks requests without a real contact, and sending a
    made-up one would break its rules.
    """
    value = os.environ.get(env_var, "").strip()
    if "@" not in value:
        raise SystemExit(
            f"{env_var} is not set. Open .env and add your name and email, "
            f"for example: {env_var}=Jane Doe jane.doe@example.com"
        )
    return value


def _wait_for_rate_limit(max_per_second: float) -> None:
    """Sleep just long enough to keep below max_per_second requests."""
    global _last_request_at
    min_gap = 1.0 / max_per_second
    wait = _last_request_at + min_gap - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    _last_request_at = time.monotonic()


def fetch(url: str, dest: Path, agent: str, max_per_second: float) -> tuple[Path, bool]:
    """Download `url` to `dest`, unless `dest` already exists (the cache).

    Returns the path and whether a download happened. The file is first
    written under a temporary name and renamed at the end, so an interrupted
    download never leaves a half file that looks like a finished one.
    """
    if dest.exists():
        return dest, False

    _wait_for_rate_limit(max_per_second)
    # gzip makes the transfer several times smaller; the SEC asks for it.
    headers = {"User-Agent": agent, "Accept-Encoding": "gzip"}
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read()
        if response.headers.get("Content-Encoding") == "gzip":
            body = gzip.decompress(body)

    dest.parent.mkdir(parents=True, exist_ok=True)
    partial = dest.with_name(dest.name + ".part")
    partial.write_bytes(body)
    partial.replace(dest)
    return dest, True
