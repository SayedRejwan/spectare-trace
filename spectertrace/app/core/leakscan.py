"""HIBP v3 breach lookup — with graceful fallback when no API key is set.

Returns:
    list[dict]   one entry per breach the email appears in
    []           account is clean (HIBP 404 OR no API key configured)
    None         lookup failed (network error, 5xx, or unknown status)

The module tries HIBP first if HIBP_API_KEY is set. If the key is absent,
it returns [] (clean) so the rest of SpecterTrace functions normally —
alias scanning and anonymity scoring still work, only breach penalties
are omitted.
"""

from __future__ import annotations

import os
import logging
from typing import Optional

import requests

log = logging.getLogger(__name__)

HIBP_BASE = "https://haveibeenpwned.com/api/v3"
API_KEY = os.getenv("HIBP_API_KEY")
USER_AGENT = os.getenv("HIBP_USER_AGENT", "SpecterTrace-Local/0.1")
TIMEOUT = 10  # seconds


def check_breach(email: str) -> Optional[list]:
    """Look up `email` against HIBP.

    Returns:
        list[dict]   breach entries if HIBP_API_KEY is set and lookup succeeds
        []           if no HIBP_API_KEY is configured (graceful fallback)
        None         if the lookup failed for another reason
    """
    if not email:
        return None

    # --- Graceful fallback: no key configured ----------
    if not API_KEY:
        log.info("HIBP_API_KEY not configured — returning clean result []")
        return []

    # --- HIBP path (unchanged from original) ----------
    headers = {
        "hibp-api-key": API_KEY,
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }
    params = {"truncateResponse": "false"}
    url = f"{HIBP_BASE}/breachedaccount/{requests.utils.quote(email)}"

    try:
        r = requests.get(url, headers=headers, params=params, timeout=TIMEOUT)
    except requests.RequestException as exc:
        log.error("HIBP request failed: %s", exc)
        return None

    if r.status_code == 200:
        return r.json()
    if r.status_code == 404:
        return []   # HIBP uses 404 for "clean account"
    if r.status_code == 401:
        log.error("HIBP rejected the API key (401)")
    elif r.status_code == 429:
        log.warning("HIBP rate-limited (429). Retry-After=%s", r.headers.get("Retry-After"))
    else:
        log.error("HIBP unexpected status %s: %s", r.status_code, r.text[:200])
    return None