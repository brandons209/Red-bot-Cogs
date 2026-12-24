import importlib.util
import os

_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "antibot", "whitelist.py")
_spec = importlib.util.spec_from_file_location("antibot_whitelist", _PATH)
whitelist = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(whitelist)


def test_expiry_from_zero_is_none():
    assert whitelist.expiry_from(0, 100.0) is None


def test_expiry_from_nonzero_adds_seconds():
    assert whitelist.expiry_from(60, 100.0) == 160.0


def test_never_expiring_entry_stays_active():
    entry = {"added_by": 1, "expires_at": None}
    assert whitelist.is_active(entry, 0.0)
    assert whitelist.is_active(entry, 10**12)


def test_active_just_before_expiry():
    entry = {"added_by": 1, "expires_at": 100.0}
    assert whitelist.is_active(entry, 99.999)


def test_inactive_exactly_at_expiry():
    entry = {"added_by": 1, "expires_at": 100.0}
    assert not whitelist.is_active(entry, 100.0)


def test_inactive_after_expiry():
    entry = {"added_by": 1, "expires_at": 100.0}
    assert not whitelist.is_active(entry, 100.001)


def test_missing_entry_is_inactive():
    assert not whitelist.is_active(None, 0.0)
    assert not whitelist.is_active({}, 0.0)


def test_later_expiry_none_wins():
    assert whitelist.later_expiry(None, 100.0) is None
    assert whitelist.later_expiry(100.0, None) is None
    assert whitelist.later_expiry(None, None) is None


def test_later_expiry_two_numbers():
    assert whitelist.later_expiry(100.0, 200.0) == 200.0
    assert whitelist.later_expiry(200.0, 100.0) == 200.0


def test_prune_removes_only_expired_and_mutates_same_dict():
    store = {
        "never": {"added_by": 1, "expires_at": None},
        "active": {"added_by": 1, "expires_at": 200.0},
        "expired": {"added_by": 1, "expires_at": 100.0},
        "at_expiry": {"added_by": 1, "expires_at": 150.0},
    }
    original_id = id(store)
    whitelist.prune(store, 150.0)
    assert id(store) == original_id
    assert set(store) == {"never", "active"}
