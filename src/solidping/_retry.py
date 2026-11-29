"""Retry policy: exponential backoff with jitter."""

from __future__ import annotations

import random
import time
from collections.abc import Callable

import httpx

# Never wait longer than this for a Retry-After, whatever the server says.
MAX_RETRY_AFTER = 60.0
BASE_DELAY = 0.5
MAX_DELAY = 8.0


def is_retryable(method: str, status: int) -> bool:
    """429 is always retried; 5xx only for methods that are safe to repeat.

    The API has no idempotency key, so a POST that failed after the server received it must not be
    sent again: only a 429 (the request was refused before any work) is retried for it.
    """
    if status == 429:
        return True
    return status >= 500 and method.upper() != "POST"


def retry_delay(attempt: int, response: httpx.Response | None) -> float:
    """Seconds to wait before retry number ``attempt + 1`` (``attempt`` starts at 0)."""
    if response is not None and response.status_code == 429:
        retry_after = response.headers.get("Retry-After", "")
        try:
            return min(max(float(retry_after), 0.0), MAX_RETRY_AFTER)
        except ValueError:
            pass
    delay = min(BASE_DELAY * 2**attempt, MAX_DELAY)
    return delay * random.uniform(0.5, 1.0)


def sleep(seconds: float) -> None:
    time.sleep(seconds)


def send_with_retries(
    send: Callable[[], httpx.Response],
    method: str,
    max_retries: int,
    on_retry: Callable[[int, str], None] | None = None,
) -> httpx.Response:
    """Call ``send`` until it succeeds or the retries are used up.

    Connection errors and timeouts raise ``httpx.TransportError`` after the last attempt; a
    retryable status is returned as is after the last attempt.
    """
    attempt = 0
    while True:
        try:
            response = send()
        except httpx.TransportError:
            # A POST is not retried on connection errors either: the server may have received it.
            if attempt >= max_retries or method.upper() == "POST":
                raise
            if on_retry:
                on_retry(attempt, "connection error")
            sleep(retry_delay(attempt, None))
            attempt += 1
            continue
        if attempt < max_retries and is_retryable(method, response.status_code):
            if on_retry:
                on_retry(attempt, f"status {response.status_code}")
            sleep(retry_delay(attempt, response))
            attempt += 1
            continue
        return response
