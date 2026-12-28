"""Pure expiry logic for the per-user whitelist. Time is passed in as `now`.

Entry shape: {"added_by": int, "expires_at": float | None}. `added_by` 0 means
auto-added on unban, and `expires_at` None means the entry never expires.
"""

from typing import Optional


def expiry_from(seconds: float, now: float) -> Optional[float]:
    """Return the expiry for `seconds` from `now`, or None for 0 (never expires)."""
    if seconds == 0:
        return None
    return now + seconds


def is_active(entry: Optional[dict], now: float) -> bool:
    """Return True if `entry` exists and has not reached its expiry."""
    if not entry:
        return False
    expires_at = entry.get("expires_at")
    if expires_at is None:
        return True
    return now < expires_at


def later_expiry(a: Optional[float], b: Optional[float]) -> Optional[float]:
    """Return the longer of two expiry values; None (never) wins over any number."""
    if a is None or b is None:
        return None
    return max(a, b)


def prune(store: dict, now: float) -> None:
    """Delete non-active entries from `store` in place."""
    for key in [key for key, entry in store.items() if not is_active(entry, now)]:
        del store[key]
