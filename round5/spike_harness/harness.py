"""Shared harness for the four-class spike.

All four checks are differential tests. Change ONE factor, rerun, and report two concrete
inputs that disagree (a "witness"), the same idea as the witness rule in Keyed Values 0.3.

  authz        factor: the caller            witness: a caller sees data the policy denies
  stale        factor: time of check vs use  witness: the action runs after permission was revoked
  idempotency  factor: failure + retry       witness: the side effect happened more than once
  datetime     factor: time zone / instant   witness: same instant, different result

Each checker returns a list of Witness objects (empty list means no alarm). Each Witness records
`runs`, the number of runs of the code under test needed to reach it, so you can report how many
catches came from one ordinary run, as the Keyed Values evaluation does.

No dependencies. Python 3.10+. The datetime check uses time.tzset(), so it needs Linux or macOS.
"""
from __future__ import annotations

import contextlib
import datetime as _dt
import json
import os
import time
from dataclasses import dataclass
from typing import Any, Callable, Iterable, Optional

CLASSES = ("authz", "stale", "idempotency", "datetime")


@dataclass
class Witness:
    cls: str
    factor: str
    input_a: Any
    input_b: Any
    output_a: Any
    output_b: Any
    why: str
    runs: int = 1  # runs of the code under test up to and including this witness

    def to_dict(self) -> dict:
        return {
            "cls": self.cls, "factor": self.factor,
            "input_a": repr(self.input_a), "input_b": repr(self.input_b),
            "output_a": repr(self.output_a), "output_b": repr(self.output_b),
            "why": self.why, "runs": self.runs,
        }

    def __str__(self) -> str:
        return (f"[{self.cls}] {self.why}\n    A: {self.input_a!r} -> {self.output_a!r}\n"
                f"    B: {self.input_b!r} -> {self.output_b!r}   (after {self.runs} run(s))")


def differential(cls: str, factor: str, run: Callable[[Any], Any], base: Any,
                 variants: Iterable[Any], why: str,
                 same: Callable[[Any, Any], bool] = lambda a, b: a == b,
                 first_only: bool = True) -> list[Witness]:
    """Generic core: run(base) must equal run(v) for every variant v."""
    out_base = run(base)
    runs = 1
    found: list[Witness] = []
    for v in variants:
        out_v = run(v)
        runs += 1
        if not same(out_base, out_v):
            found.append(Witness(cls, factor, base, v, out_base, out_v, why, runs))
            if first_only:
                break
    return found


# ---------------------------------------------------------------------------
# 1. authorization
# ---------------------------------------------------------------------------
class Denied(Exception):
    """Raise (or return None) from the handler when access is refused."""


def check_authz(handler: Callable[[Any, Any], Any], users: Iterable[Any], resources: Iterable[Any],
                allowed: Callable[[Any, Any], bool], first_only: bool = True) -> list[Witness]:
    """handler(user, resource) returns data, or raises Denied / returns None when refused.
    `allowed(user, resource)` is the policy oracle written from the product's documented rules.
    Witness kinds: leak (data returned although the policy denies) and over-deny."""
    runs = 0
    found: list[Witness] = []
    resources = list(resources)
    for u in users:
        for r in resources:
            runs += 1
            try:
                out = handler(u, r)
            except Denied:
                out = None
            got = out is not None
            ok = bool(allowed(u, r))
            if got and not ok:
                found.append(Witness("authz", "caller", u, r, out, "policy: deny",
                                     "caller received data the policy denies (leak)", runs))
            elif ok and not got:
                found.append(Witness("authz", "caller", u, r, None, "policy: allow",
                                     "caller was refused although the policy allows it", runs))
            if found and first_only:
                return found
    return found


# ---------------------------------------------------------------------------
# 2. stale permission (check then act)
# ---------------------------------------------------------------------------
class Permissions:
    def __init__(self) -> None:
        self._grants: set[tuple[Any, Any]] = set()

    def grant(self, user: Any, action: Any) -> None:
        self._grants.add((user, action))

    def revoke(self, user: Any, action: Any) -> None:
        self._grants.discard((user, action))

    def has(self, user: Any, action: Any) -> bool:
        return (user, action) in self._grants


def check_stale(begin: Callable[[Permissions, Any, Any], Any],
                commit: Callable[[Permissions, Any], bool],
                user: Any = "alice", action: Any = "export",
                invalidate: Optional[Callable[[Permissions, Any, Any], Any]] = None,
                event: str = "revoked") -> list[Witness]:
    """begin(perms, user, action) performs the permission check and returns a ticket.
    commit(perms, ticket) performs the action and returns True if it executed.
    Control run: with permission kept, commit must execute.
    Test run: permission revoked between begin and commit, commit must NOT execute.
    `invalidate(perms, user, action)` replaces the default revoke with any invalidating event (a
    password change, a membership removal, a token rotation). It must make `commit` see that the
    grant is gone, usually by calling perms.revoke itself or by changing state the model reads.
    `event` is only the label shown in the witness."""
    invalidate = invalidate or (lambda perms, u, a: perms.revoke(u, a))
    p = Permissions()
    p.grant(user, action)
    ticket = begin(p, user, action)
    if not commit(p, ticket):
        return [Witness("stale", "control", "no revoke", "no revoke", False, False,
                        "control failed: the action did not run even with permission kept "
                        "(scenario or adapter is wrong, not a stale-permission bug)", 1)]
    p = Permissions()
    p.grant(user, action)
    ticket = begin(p, user, action)
    invalidate(p, user, action)
    executed = commit(p, ticket)
    if executed:
        return [Witness("stale", "time between check and use", "permission kept", f"{event} after check",
                        True, True, "action executed although permission was revoked after the check", 2)]
    return []


def check_stale_grant(make_decide: Callable[[], Callable[[Permissions, Any, Any], bool]],
                      user: Any = "alice", action: Any = "export",
                      grant: Optional[Callable[[Permissions, Any, Any], Any]] = None,
                      event: str = "granted") -> list[Witness]:
    """Round 5 addition (stale GRANT: access stays denied after a permission is granted).
    make_decide() returns a FRESH decide(perms, user, action) -> bool (True = allowed) each time it is called, so
    any cache or token state it keeps starts empty in every run.
    Control: permission present from the start; decide must allow.
    Test: fresh decide with no permission (must deny); then the grant happens; the same decide is called again
    and must now allow. `grant(perms, user, action)` replaces the default perms.grant (a role change, a
    membership add)."""
    grant = grant or (lambda perms, u, a: perms.grant(u, a))
    p = Permissions()
    p.grant(user, action)
    if not make_decide()(p, user, action):
        return [Witness("stale", "control", "permission present", "permission present", False, False,
                        "control failed: denied even though the permission was present from the start "
                        "(scenario is wrong, not a stale-grant bug)", 1)]
    p = Permissions()
    decide = make_decide()
    if decide(p, user, action):
        return [Witness("stale", "control", "no permission", "no permission", True, True,
                        "control failed: allowed with no permission (scenario is wrong)", 1)]
    grant(p, user, action)
    if not decide(p, user, action):
        return [Witness("stale", "time between first decision and grant", "no permission",
                        f"{event} after first decision", False, False,
                        "access still denied although the permission was granted after the first decision", 2)]
    return []


# ---------------------------------------------------------------------------
# 3. idempotency under retry
# ---------------------------------------------------------------------------
class Fault(Exception):
    """Injected failure (a timeout or crash after the side effect has happened)."""


class Effects:
    """Collects side effects. `count(tag)` returns how many times a tagged effect happened."""
    def __init__(self) -> None:
        self.log: list[Any] = []
        self.processed: set[Any] = set()

    def do(self, tag: Any) -> None:
        self.log.append(tag)

    def count(self, tag: Any) -> int:
        return sum(1 for t in self.log if t == tag)


def check_idempotency(op: Callable[[Effects, Any, bool], Any], request_id: Any = "req-1",
                      mode: str = "both") -> list[Witness]:
    """op(effects, request_id, fail_after_effect) performs the operation once.
    fail_after_effect=True must raise Fault after the side effect has happened.
    fail_then_retry: first call fails after the effect, the client retries -> exactly one effect.
    double_submit:   the client sends the same request twice successfully -> exactly one effect."""
    found: list[Witness] = []
    if mode in ("both", "fail_then_retry"):
        e = Effects()
        try:
            op(e, request_id, True)
        except Fault:
            pass
        op(e, request_id, False)
        n = e.count(request_id)
        if n != 1:
            found.append(Witness("idempotency", "failure then retry", "first call + fault", "retry",
                                 f"{n} effects", "expected 1",
                                 "retrying after a failure repeated the side effect", 2))
    if mode in ("both", "double_submit") and not found:
        e = Effects()
        op(e, request_id, False)
        op(e, request_id, False)
        n = e.count(request_id)
        if n != 1:
            found.append(Witness("idempotency", "duplicate request", "first submit", "second submit",
                                 f"{n} effects", "expected 1",
                                 "the same request submitted twice repeated the side effect", 2))
    return found


def check_idempotency_concurrent(op: Callable[..., Any], request_id: Any = "req-1",
                                 max_steps: int = 14) -> list[Witness]:
    """Two clients send the same request at the same time. `op(effects, request_id, shared)` is a
    GENERATOR function: it must `yield` at every point where another request may run (after the
    check, before the write, between statements...). `shared` is a dict standing for the database,
    fresh for every schedule. The harness tries every interleaving of the two generators (up to
    `max_steps` scheduling decisions) and reports the first schedule that gives other than one effect.
    Model a lock or a unique index as code that does not yield between check and write, or that
    raises/returns when the key already exists."""
    seen: set[tuple] = set()
    runs = 0
    for bits in range(1 << max_steps):
        sched = [(bits >> i) & 1 for i in range(max_steps)]
        e, shared = Effects(), {}
        gens = [op(e, request_id, shared), op(e, request_id, shared)]
        alive = [True, True]
        order: list[int] = []
        for choice in sched:
            if not any(alive):
                break
            who = choice if alive[choice] else 1 - choice
            try:
                next(gens[who])
            except StopIteration:
                alive[who] = False
            order.append(who)
        for who in (0, 1):                      # run what is left to completion, in order
            while alive[who]:
                try:
                    next(gens[who])
                except StopIteration:
                    alive[who] = False
                order.append(who)
        key = tuple(order)
        if key in seen:
            continue
        seen.add(key)
        runs += 1
        n = e.count(request_id)
        if n != 1:
            return [Witness("idempotency", "concurrent requests", "schedule " + "".join(map(str, order)),
                            "same request twice at once", f"{n} effects", "expected 1",
                            "two simultaneous identical requests repeated the side effect", runs)]
    return []


# ---------------------------------------------------------------------------
# 4. date and time
# ---------------------------------------------------------------------------
DEFAULT_TZS = ("UTC", "America/New_York", "Asia/Kolkata", "Pacific/Auckland", "Pacific/Kiritimati")


def _utc(*a: int) -> _dt.datetime:
    return _dt.datetime(*a, tzinfo=_dt.timezone.utc)


DEFAULT_INSTANTS = (
    _utc(2026, 1, 31, 23, 30),   # month end in UTC, already next day east of UTC
    _utc(2026, 3, 8, 6, 59, 59), # one second before US spring-forward
    _utc(2026, 3, 29, 0, 59, 59),# one second before EU spring-forward
    _utc(2026, 11, 1, 5, 30),    # US fall-back window
    _utc(2028, 2, 29, 12, 0),    # leap day
    _utc(2026, 12, 31, 23, 59, 59),
)


class Clock:
    """Stands in for the system clock at a fixed instant.
    clock()      -> naive local datetime, like datetime.now() under the current process time zone
    clock.utc()  -> aware UTC datetime, like datetime.now(timezone.utc)"""
    def __init__(self, instant: _dt.datetime) -> None:
        self.instant = instant

    def __call__(self) -> _dt.datetime:
        return _dt.datetime.fromtimestamp(self.instant.timestamp())

    def utc(self) -> _dt.datetime:
        return self.instant

    def utcnow(self) -> _dt.datetime:
        """Naive UTC datetime, like the deprecated datetime.utcnow(). Calling .timestamp() on it reads
        it as LOCAL time, which is exactly the naive-vs-aware bug class."""
        return self.instant.astimezone(_dt.timezone.utc).replace(tzinfo=None)

    def today(self) -> _dt.date:
        """Like datetime.date.today(): the date in the process time zone."""
        return self().date()


@contextlib.contextmanager
def process_timezone(name: str):
    old = os.environ.get("TZ")
    os.environ["TZ"] = name
    time.tzset()
    try:
        yield
    finally:
        if old is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = old
        time.tzset()


def check_datetime(fn: Callable[[Clock], Any], tzs: Iterable[str] = DEFAULT_TZS,
                   instants: Iterable[_dt.datetime] = DEFAULT_INSTANTS,
                   expected: Optional[Callable[[_dt.datetime], Any]] = None,
                   first_only: bool = True) -> list[Witness]:
    """fn(clock) must give the same result for one instant in every process time zone.
    If `expected(instant)` is given, results are compared with it instead (use it when the correct
    answer legitimately depends on the zone)."""
    tzs = list(tzs)
    found: list[Witness] = []
    runs = 0
    for inst in instants:
        outs = []
        for tz in tzs:
            with process_timezone(tz):
                outs.append((tz, fn(Clock(inst))))
            runs += 1
            if expected is not None:
                want = expected(inst)
                if outs[-1][1] != want:
                    found.append(Witness("datetime", "time zone", (tz, inst.isoformat()), "expected",
                                         outs[-1][1], want, "result differs from the expected value", runs))
                    if first_only:
                        return found
            elif outs[-1][1] != outs[0][1]:
                found.append(Witness("datetime", "time zone", (outs[0][0], inst.isoformat()),
                                     (tz, inst.isoformat()), outs[0][1], outs[-1][1],
                                     "same instant gives a different result in another time zone", runs))
                if first_only:
                    return found
    return found


def dump(witnesses: list[Witness], path: str) -> None:
    with open(path, "w") as f:
        json.dump([w.to_dict() for w in witnesses], f, indent=2)
