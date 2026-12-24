"""Sanity tests for check_stale_grant, written before any real case was converted (Round 5, Part B)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_stale_grant  # noqa: E402


def correct():
    return lambda perms, u, a: perms.has(u, a)


def never_expiring_negative_cache():
    seen = {}
    def decide(perms, u, a):
        if (u, a) in seen:
            return seen[(u, a)]
        seen[(u, a)] = perms.has(u, a)
        return seen[(u, a)]
    return decide


def negative_cache_invalidated_on_grant():
    seen = {}
    def decide(perms, u, a):
        key = (u, a, perms.has(u, a))      # the key includes the grant state, so a grant misses the cache
        if key not in seen:
            seen[key] = perms.has(u, a)
        return seen[key]
    return decide


def always_deny():
    return lambda perms, u, a: False


def always_allow():
    return lambda perms, u, a: True


def test_all():
    assert check_stale_grant(correct) == []
    assert check_stale_grant(negative_cache_invalidated_on_grant) == []
    w = check_stale_grant(never_expiring_negative_cache)
    assert len(w) == 1 and w[0].factor.startswith("time between") and w[0].runs == 2
    assert check_stale_grant(always_deny)[0].factor == "control"      # scenario wrong, not a bug
    assert check_stale_grant(always_allow)[0].factor == "control"
    print("stale-grant sanity tests passed")


if __name__ == "__main__":
    test_all()
