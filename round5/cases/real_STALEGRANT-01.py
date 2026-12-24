"""Real case STALEGRANT-01 (re-expressed by hand from the fix diff; Python -> Python model)   [ROUND 5, Part B, query 3]

Project:  anonymousobject/shuushuu-api   Language of original: Python
Fix commit: 22ad3eeddde7df779d8f4029b77f41de236c3998 (merge of PR #441)   Date: 2026-11-06 (verified with git)
Source:   PR #441 https://github.com/anonymousobject/shuushuu-api/pull/441
Oracle:   PR text (fix author; no separate issue; weak evidence): permissions are cached per user in Redis for 300 s, and add_user_to_group, remove_user_from_group and delete_group changed a user's effective permissions without clearing that cache; the fix clears it after the commit. Only the add (grant) direction is modelled.
Model:    decide reads the per-user permission set from a cache filled on the first call. Grant = the user is added to a group that carries the permission. Buggy: the add-to-group handler leaves the cache alone. Fixed: it invalidates the user's cache entry after the commit.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_stale_grant  # noqa: E402

STATE = {}


def _make(invalidate_on_add):
    def make_decide():
        STATE.clear()
        STATE["cache"] = {}

        def decide(perms, user, action):
            if user not in STATE["cache"]:
                STATE["cache"][user] = {a for (u, a) in perms._grants if u == user}
            return action in STATE["cache"][user]
        return decide

    def add_user_to_group(perms, user, action):
        perms.grant(user, action)                        # the membership row is committed
        if invalidate_on_add:
            STATE["cache"].pop(user, None)               # invalidate_user_permissions(redis, user_id)
    return make_decide, add_user_to_group


def buggy():
    make, grant = _make(False)
    return check_stale_grant(make, grant=grant, event="added to group")


def fixed():
    make, grant = _make(True)
    return check_stale_grant(make, grant=grant, event="added to group")
