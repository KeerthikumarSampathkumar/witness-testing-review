"""Real case STALEGRANT-02 (re-expressed by hand from the fix diff; Rust -> Python model)   [ROUND 5, Part B, query 3]

Project:  artifact-keeper/artifact-keeper   Language of original: Rust
Fix commit: 77b3a69769aeec2053a7a19b002ba7584b9befbf   Date: 2026-11-18 (verified with git)
Source:   PR #5968 https://github.com/artifact-keeper/artifact-keeper/pull/5968 (closes issue #5607)
Oracle:   PR text (fix author; the issue #5607 text was not read): group membership and group-delete handlers relied only on a database NOTIFY to flush the permission cache; where it was not delivered, a removed member kept the group's grants for up to the 30 s cache and an added one waited as long. The fix flushes the cache in the handler. Only the add (grant) direction is modelled.
Model:    decide reads a process-wide permission cache filled on first use (30 s lifetime in the original, not modelled). Grant = members added to a group. Buggy: the handler only emits an event; no listener runs, so the cache stays. Fixed: the handler also invalidates the whole cache.
Note:     same shape as STALEGRANT-01; the two cases are not independent in design.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_stale_grant  # noqa: E402

STATE = {}


def _make(flush_in_handler):
    def make_decide():
        STATE.clear()
        STATE["cache"] = {}

        def decide(perms, user, action):
            if user not in STATE["cache"]:
                STATE["cache"][user] = {a for (u, a) in perms._grants if u == user}
            return action in STATE["cache"][user]
        return decide

    def add_members(perms, user, action):
        perms.grant(user, action)                        # membership written
        STATE.setdefault("events", []).append("group.member_added")   # event bus emit; no listener in this model
        if flush_in_handler:
            STATE["cache"].clear()                       # permission_service.invalidate_cache()
    return make_decide, add_members


def buggy():
    make, grant = _make(False)
    return check_stale_grant(make, grant=grant, event="members added")


def fixed():
    make, grant = _make(True)
    return check_stale_grant(make, grant=grant, event="members added")
