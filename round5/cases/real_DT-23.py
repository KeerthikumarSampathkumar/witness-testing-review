"""Real case DT-23 (re-expressed by hand from the fix diff; Python -> Python model)   [ROUND 5, Part A, query 7, cron next run across DST]

Project:  kirodotdev/KiroCrew   Language of original: Python
Fix commit: 3faf71c133c71f04f282a8742752f980971053ce   Date: 2026-10-27 (verified with git)
Source:   PR #24718 https://github.com/kirodotdev/KiroCrew/pull/24718
Cause:    schedule or cron next run across DST   (same project and same underlying croniter behaviour as DT-22, a different code path: the human-readable schedule label)
Oracle:   PR text (fix author): a fixed-time job's label must show the hour the job runs on both sides of a DST change; a 3 AM job read 4:00 AM PST the day before a fall-back.
Model:    the label hour of the next run of a daily 03:00 job in America/Los_Angeles. Buggy: shifted twice. Fixed: wall clock stepped, zone attached. Same double-shift note as DT-22.
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
from spike_harness import check_datetime  # noqa: E402
from spike_harness.harness import _utc  # noqa: E402
from _cron_model import next_run_utc  # noqa: E402

LA = "America/Los_Angeles"
INSTANTS = (_utc(2026, 10, 31, 20, 0), _utc(2026, 3, 7, 20, 0), _utc(2026, 7, 1, 20, 0), _utc(2026, 11, 2, 20, 0))


def _label(now_utc, fixed):
    nxt = next_run_utc(now_utc, LA, 3, 0, fixed).astimezone(ZoneInfo(LA))
    return nxt.strftime("%I:%M %p %Z").lstrip("0")


def _expected(inst):
    # oracle written from the PR text, independent of the model: the first 03:00 wall-clock time in the zone after now, as shown
    tz = ZoneInfo(LA)
    local = inst.astimezone(tz)
    for add in (0, 1, 2):
        cand = dt.datetime.combine(local.date() + dt.timedelta(days=add), dt.time(3, 0), tzinfo=tz)
        if cand > inst:
            return cand.strftime("%I:%M %p %Z").lstrip("0")


def buggy():
    return check_datetime(lambda c: _label(c.utc(), False), instants=INSTANTS, expected=_expected)


def fixed():
    return check_datetime(lambda c: _label(c.utc(), True), instants=INSTANTS, expected=_expected)
