"""Real case DT-21 (re-expressed by hand from the fix diff; TypeScript -> Python model)   [ROUND 5, Part A, query 6, leap day]

Project:  isaacbarcroft/family-tree   Language of original: TypeScript
Fix commit: 216303c (single commit of PR #82; merge commit 0631d2dd08af60d2467959c4bb2ffd45b57701b6)   Date: 2026-11-04 (merge; verified with git)
Source:   PR #82 https://github.com/isaacbarcroft/family-tree/pull/82
Cause:    leap day
Oracle:   PR text (written by the fix author, with an AI agent; personal project, weak evidence): a Feb 29 birthday must not become Mar 1 in a non-leap year; the fix observes it on Feb 28.
Model:    next occurrence of a Feb 29 birth date, from today's date. Buggy: new Date(year, 1, 29), which JavaScript turns into Mar 1 in a non-leap year. Fixed: clamp to the last day of February.
          The bug depends on the instant (the year), not on the time zone, so only the UTC zone is used and the instants are chosen on both sides of a non-leap February.
"""
import calendar
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_datetime  # noqa: E402
from spike_harness.harness import _utc  # noqa: E402

INSTANTS = (_utc(2027, 2, 27, 12, 0), _utc(2026, 12, 31, 12, 0), _utc(2028, 2, 29, 12, 0), _utc(2027, 3, 2, 12, 0))


def _occurrence(year, clamp):
    if clamp:
        return dt.date(year, 2, 29 if calendar.isleap(year) else 28)
    # JavaScript new Date(year, 1, 29): an out-of-range day overflows into March
    return dt.date(year, 2, 28) + dt.timedelta(days=1) if not calendar.isleap(year) else dt.date(year, 2, 29)


def _next_birthday(clock, clamp):
    today = clock.today()
    nxt = _occurrence(today.year, clamp)
    if nxt < today:
        nxt = _occurrence(today.year + 1, clamp)
    return nxt.isoformat()


def _expected(inst):
    today = inst.date()
    cand = dt.date(today.year, 2, 29 if calendar.isleap(today.year) else 28)
    if cand < today:
        y = today.year + 1
        cand = dt.date(y, 2, 29 if calendar.isleap(y) else 28)
    return cand.isoformat()


def buggy():
    return check_datetime(lambda c: _next_birthday(c, False), tzs=("UTC",), instants=INSTANTS, expected=_expected)


def fixed():
    return check_datetime(lambda c: _next_birthday(c, True), tzs=("UTC",), instants=INSTANTS, expected=_expected)
