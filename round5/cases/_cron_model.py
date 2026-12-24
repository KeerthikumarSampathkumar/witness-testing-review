"""Shared model for the two KiroCrew cases: next run of a fixed-time daily cron job in a named zone."""
import datetime as dt
from zoneinfo import ZoneInfo


def next_run_utc(now_utc, tz_name, hour, minute, fixed):
    tz = ZoneInfo(tz_name)
    base = now_utc.astimezone(tz)
    wall = base.replace(tzinfo=None, hour=hour, minute=minute, second=0, microsecond=0)
    if wall <= base.replace(tzinfo=None):
        wall += dt.timedelta(days=1)
    right = wall.replace(tzinfo=tz)                                  # wall time with the zone attached (the fix)
    if fixed:
        return right.astimezone(dt.timezone.utc)
    # croniter 2 with an aware start: a run past a DST change is shifted by the offset change a second time
    shift = base.utcoffset() - right.utcoffset()
    return right.astimezone(dt.timezone.utc) + shift
