"""Real case DT-22 (re-expressed by hand from the fix diff; Python -> Python model)   [ROUND 5, Part A, query 7, cron next run across DST]

Project:  kirodotdev/KiroCrew   Language of original: Python
Fix commit: 83ec53299bec0cd1d3cec3b3a22756401ac63a59   Date: 2026-11-07 (verified with git)
Source:   PR #32403 https://github.com/kirodotdev/KiroCrew/pull/32403
Cause:    schedule or cron next run across DST
Oracle:   PR text (fix author; no separate issue): a job's next run must stay at its configured wall time when it falls past a DST change; the old code started croniter from an aware time, which shifted the run by the offset change a second time.
Model:    next run of a daily 09:30 job in America/New_York as a UTC instant. Buggy: aware start (shifted twice). Fixed: wall clock stepped, zone attached.
          NOTE: the double shift is the PR's description of a croniter 2 behaviour, modelled here by adding the offset change once more; it is not croniter itself.
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
from spike_harness import check_datetime  # noqa: E402
from _cron_model import next_run_utc  # noqa: E402


def _expected(inst):
    # oracle written from the PR text, independent of the model: the first 09:30 wall-clock time in the zone after now
    tz = ZoneInfo("America/New_York")
    local = inst.astimezone(tz)
    for add in (0, 1, 2):
        cand = dt.datetime.combine(local.date() + dt.timedelta(days=add), dt.time(9, 30), tzinfo=tz)
        if cand > inst:
            return cand.astimezone(dt.timezone.utc).isoformat()


def buggy():
    return check_datetime(lambda c: next_run_utc(c.utc(), "America/New_York", 9, 30, False).isoformat(), expected=_expected)


def fixed():
    return check_datetime(lambda c: next_run_utc(c.utc(), "America/New_York", 9, 30, True).isoformat(), expected=_expected)
