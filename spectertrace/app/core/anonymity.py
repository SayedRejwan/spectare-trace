"""Anonymity score (0-100). Higher = harder to deanonymize the target.

Scoring model (subtractive, capped per category):
  - breaches:        -10 per breach,        cap -50
  - alias platforms: -5  per confirmed hit, cap -25
  - social profiles: -3  per profile,       cap -25

The aliases param is the dict returned by aliashunter.search_alias(), where
each value is an AliasResult with an 'exists' field that may be True/False/None.
We only count exists=True. None (\"unknown\") is NOT counted — anonymity is a
conservative metric; only confirmed exposure should reduce it.
"""

from __future__ import annotations

from typing import Iterable, Mapping, Any


def _count_alias_hits(aliases: Mapping[str, Any] | Iterable | None) -> int:
    """Count platforms where the username is confirmed to exist."""
    if not aliases:
        return 0
    if isinstance(aliases, Mapping):
        hits = 0
        for v in aliases.values():
            # New shape: {"exists": bool|None, "url": ..., ...}
            if isinstance(v, Mapping):
                if v.get("exists") is True:
                    hits += 1
            # Backward-compat with the old boolean-valued shape
            elif v is True:
                hits += 1
        return hits
    # Old-shape fallback: iterable of booleans / truthy values
    return sum(1 for v in aliases if v)


def calculate_score(leaks, aliases, social_profiles) -> int:
    score = 100
    score -= min(len(leaks or []) * 10, 50)
    score -= min(_count_alias_hits(aliases) * 5, 25)
    score -= min(len(social_profiles or []) * 3, 25)
    return max(0, score)