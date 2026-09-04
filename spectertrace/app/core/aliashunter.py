"""Username/alias presence check across major platforms.

Strategy: do NOT rely on `status_code == 200` against the public web URL — that
gives false positives (GitHub serves a 200 page for nonexistent users, X/Twitter
302-redirects, Reddit shows a generic page). Use platform-specific signals
instead: JSON APIs where they exist, otherwise body-sniff for "not found" markers.

Return shape:
    {
      "github":  {"exists": True,  "url": "https://github.com/<u>"},
      "reddit":  {"exists": False, "url": "https://reddit.com/user/<u>"},
      "twitter": {"exists": None,  "url": "...", "error": "ratelimited"},
      ...
    }
exists=None means "we couldn't determine" (rate-limited, network error, etc.) —
the caller should treat None as "unknown", not "absent".
"""

from __future__ import annotations

import logging
from typing import Optional, TypedDict

import requests

log = logging.getLogger(__name__)

# Use a realistic browser UA to avoid 403s
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
TIMEOUT = 10


class AliasResult(TypedDict, total=False):
    exists: Optional[bool]
    url: str
    error: str


def _safe_json(r: requests.Response) -> dict | None:
    """Safely parse JSON, return None if response isn't valid JSON."""
    try:
        return r.json()
    except requests.exceptions.JSONDecodeError:
        return None


def _github(username: str) -> AliasResult:
    """GitHub user API: 200 → exists, 404 → not found, 403 → rate limited, anything else → unknown."""
    url = f"https://api.github.com/users/{username}"
    public = f"https://github.com/{username}"
    try:
        r = requests.get(url, headers={"User-Agent": UA, "Accept": "application/vnd.github+json"}, timeout=TIMEOUT)
    except requests.RequestException as exc:
        return {"exists": None, "url": public, "error": str(exc)}
    if r.status_code == 200:
        return {"exists": True, "url": public}
    if r.status_code == 404:
        return {"exists": False, "url": public}
    if r.status_code == 403:
        # Rate limited - check if it's a rate limit response vs forbidden
        return {"exists": None, "url": public, "error": "ratelimited"}
    return {"exists": None, "url": public, "error": f"http_{r.status_code}"}


def _reddit(username: str) -> AliasResult:
    """Reddit about.json: 200 → exists (unless 'is_suspended'), 404 → not found.
    Use old.reddit.com which is more permissive, and include a proper UA.
    Handles 302 redirects to login, HTML responses, and 403 blocks.
    """
    url = f"https://old.reddit.com/user/{username}/about.json"
    public = f"https://www.reddit.com/user/{username}"
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=TIMEOUT, allow_redirects=True)
    except requests.RequestException as exc:
        return {"exists": None, "url": public, "error": str(exc)}

    # Check if we got redirected to login page (302 then 200 HTML)
    if r.status_code == 200:
        data = _safe_json(r)
        if data:
            return {"exists": bool(data.get("data", {}).get("id")), "url": public}
        # Got HTML instead of JSON - likely blocked or login wall
        text = r.text.lower()
        if "login" in text or "sign in" in text or "blocked" in text:
            return {"exists": None, "url": public, "error": "login_wall_or_blocked"}
        return {"exists": None, "url": public, "error": "non_json_response"}
    if r.status_code == 404:
        return {"exists": False, "url": public}
    if r.status_code == 429:
        return {"exists": None, "url": public, "error": "ratelimited"}
    if r.status_code == 403:
        # Try the new Reddit API as fallback
        return _reddit_new_api(username)
    return {"exists": None, "url": public, "error": f"http_{r.status_code}"}


def _reddit_new_api(username: str) -> AliasResult:
    """Fallback: try the new Reddit API."""
    url = f"https://www.reddit.com/user/{username}/about.json"
    public = f"https://www.reddit.com/user/{username}"
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=TIMEOUT, allow_redirects=True)
    except requests.RequestException as exc:
        return {"exists": None, "url": public, "error": str(exc)}
    if r.status_code == 200:
        data = _safe_json(r)
        if data:
            return {"exists": bool(data.get("data", {}).get("id")), "url": public}
        return {"exists": None, "url": public, "error": "non_json_response"}
    if r.status_code == 404:
        return {"exists": False, "url": public}
    if r.status_code == 429:
        return {"exists": None, "url": public, "error": "ratelimited"}
    return {"exists": None, "url": public, "error": f"http_{r.status_code}"}


def _medium(username: str) -> AliasResult:
    """Medium: check for 404 or 'not found' content markers.
    Many handles return 200 but serve a 'user not found' page — check body.
    Also handles 410 (account suspended/gone).
    Modern Medium returns 200 with embedded JSON (Apollo state) containing user data.
    """
    url = f"https://medium.com/@{username}"
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=TIMEOUT, allow_redirects=True)
    except requests.RequestException as exc:
        return {"exists": None, "url": url, "error": str(exc)}
    if r.status_code == 404:
        return {"exists": False, "url": url}
    if r.status_code == 410:
        return {"exists": False, "url": url}  # Account suspended/gone
    if r.status_code == 200:
            text = r.text.lower()

            # Check for explicit NOT FOUND markers in Apollo state FIRST
            not_found_apollo_markers = [
                f'"userresult({{"id":null,"username":"{username.lower()}"}})":{{\\"__typename__":\\"notfound\\"}}',
                '"__typename__":\\"notfound\\"',
            ]
            if any(marker in text for marker in not_found_apollo_markers):
                return {"exists": False, "url": url}

            # Modern Medium embeds user data in __APOLLO_STATE__ or similar
            # Check for POSITIVE existence signals FIRST (more reliable)
            # Look for actual user profile data, not just URL patterns in page template
            positive_markers = [
                '"userslug":',           # Actual user slug in Apollo state
                '"username":',           # User object field
                '"name":',               # User display name field
                '"followercount":',      # Follower count (number)
                '"followingcount":',     # Following count (number)
                '"socialstats":',        # Social stats object
                '"issuspended":',        # Suspension status
                '"vieweredge":',         # Viewer edge (auth context)
                f'"userresult({{"username":"{username.lower()}"}})":{{\\"__typename__":\\"user\\"}}',
                f'"user({{"username":"{username.lower()}"}})":{{\\"__typename__":\\"user\\"}}',
            ]
            if any(marker in text for marker in positive_markers):
                return {"exists": True, "url": url}

            # Also check for profile-specific meta tags
            profile_meta_markers = [
                f'"@id": "https://medium.com/@{username}"',
                f'medium.com/@{username}"',
            ]
            if any(marker in text for marker in profile_meta_markers):
                return {"exists": True, "url": url}

            # Only if NO positive signals, check for explicit "not found" markers
            not_found_markers = [
                "this account doesn't exist",
                "user not found",
                "page not found",
                "404",
                "the page you're looking for doesn't exist",
                "account suspended",
                "410",
            ]
            if any(marker in text for marker in not_found_markers):
                return {"exists": False, "url": url}

            # If we can't determine, mark as unknown rather than false positive
            return {"exists": None, "url": url, "error": "ambiguous_200"}
    return {"exists": None, "url": url, "error": f"http_{r.status_code}"}


def _twitter(username: str) -> AliasResult:
    """
    X/Twitter is unreliable to probe anonymously — they aggressively block
    unauthenticated scrapers and the public profile URL 200s in odd ways. Mark
    as 'unknown' unless we get a clean signal. Honest > misleading.
    """
    url = f"https://twitter.com/{username}"
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=TIMEOUT, allow_redirects=False)
    except requests.RequestException as exc:
        return {"exists": None, "url": url, "error": str(exc)}
    # Twitter usually returns 200 with a JS shell regardless of user existence,
    # so we cannot conclude existence from the public endpoint alone.
    return {"exists": None, "url": url, "error": "requires_auth_to_verify"}


_PROBES = {
    "github": _github,
    "reddit": _reddit,
    "medium": _medium,
    "twitter": _twitter,
}


def search_alias(username: str) -> dict[str, AliasResult]:
    """Run all platform probes for `username`. Returns dict keyed by platform."""
    if not username:
        return {}
    return {name: probe(username) for name, probe in _PROBES.items()}