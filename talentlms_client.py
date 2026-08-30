"""TalentLMS API V2 client: API-key headers (X-API-Key + X-API-Version) against
https://{subdomain}.talentlms.com/api/v2, typed errors, bounded 429/5xx retry
with jitter (same retry pattern as the session's other connectors)."""
from __future__ import annotations

import asyncio
import random
from typing import Any

import httpx

# App-declared structured error codes (V32)
TL_AUTH_FAILED = "TL_AUTH_FAILED"
TL_FORBIDDEN = "TL_FORBIDDEN"
TL_NOT_FOUND = "TL_NOT_FOUND"
TL_RATE_LIMITED = "TL_RATE_LIMITED"
TL_UPSTREAM = "TL_UPSTREAM"
TL_VALIDATION = "TL_VALIDATION"
TL_NO_CONNECTION = "TL_NO_CONNECTION"
TL_UNEXPECTED = "TL_UNEXPECTED"

_API_VERSION = "2025-01-01"
_MAX_ATTEMPTS = 4
_TIMEOUT = httpx.Timeout(30.0, connect=10.0)


class TalentLMSError(Exception):
    """Typed upstream failure; handlers convert it to ActionResult.error."""

    def __init__(self, code: str, message: str, status: int = 0) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def _err(code: str, message: str, status: int = 0) -> TalentLMSError:
    return TalentLMSError(code, message, status)


def _code_for(status: int) -> str:
    if status == 401:
        return TL_AUTH_FAILED
    if status == 403:
        return TL_FORBIDDEN
    if status == 404:
        return TL_NOT_FOUND
    if status == 429:
        return TL_RATE_LIMITED
    if status >= 500:
        return TL_UPSTREAM
    return TL_VALIDATION


def _message_from(body: Any, status: int) -> str:
    if isinstance(body, dict):
        msg = body.get("message") or body.get("error") or body.get("detail")
        if msg:
            return str(msg)
    return f"TalentLMS API error {status}"


def _build_base(subdomain: str) -> str:
    sub = subdomain.strip().lower()
    sub = sub.replace("https://", "").replace("http://", "").rstrip("/")
    if "." in sub:
        sub = sub.split(".")[0]
    return f"https://{sub}.talentlms.com/api/v2"


def _headers(conn: dict) -> dict[str, str]:
    return {
        "X-API-Key": conn["api_key"],
        "X-API-Version": _API_VERSION,
        "Accept": "application/json",
    }


async def request(
    conn: dict,
    method: str,
    path: str,
    *,
    params: dict | None = None,
    body: dict | None = None,
) -> Any:
    """Call the TalentLMS V2 API with bounded retry on 429/5xx."""
    base = _build_base(conn["subdomain"])
    url = f"{base}{path}"
    attempt = 0
    while True:
        attempt += 1
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT) as http:
                resp = await http.request(
                    method, url, headers=_headers(conn), params=params, json=body,
                )
        except httpx.HTTPError as exc:
            if attempt >= _MAX_ATTEMPTS:
                raise _err(TL_UNEXPECTED, f"Network error talking to TalentLMS: {exc}")
            await asyncio.sleep((2 ** attempt) + random.random())
            continue

        if resp.status_code in (429,) or resp.status_code >= 500:
            if attempt >= _MAX_ATTEMPTS:
                raise _err(_code_for(resp.status_code), _message_from(_safe_json(resp), resp.status_code), resp.status_code)
            await asyncio.sleep((2 ** attempt) + random.random())
            continue

        data = _safe_json(resp)
        if resp.status_code >= 400:
            raise _err(_code_for(resp.status_code), _message_from(data, resp.status_code), resp.status_code)
        return data


def _safe_json(resp: httpx.Response) -> Any:
    try:
        return resp.json()
    except ValueError:
        return {"message": resp.text[:300]}
