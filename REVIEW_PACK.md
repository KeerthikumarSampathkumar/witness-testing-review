# Review pack: 10 cases
Read `HOW_TO_REVIEW.md` first. For each case: open the link to the real fix, read the short rewrite, answer four questions.

---

## AUTHZ-12 (authz), GladysAssistant/Gladys

- Real fix: https://github.com/GladysAssistant/Gladys/pull/2115
- Fix commit: `344ad9b8ca3078d9292dd95f2dd7b9172bc6ebbe`, date 2024-09-13
- Language of the original: JavaScript
- Title of the report or fix: Prevent user from updating his own role
- How the expected behaviour was taken: PR text for a privately reported issue; no published advisory.

**The rewrite** (`cases/real_AUTHZ-12.py`), the function `buggy` is the version before the fix, `fixed` the version after:

```python
"""Real case AUTHZ-12 (re-expressed by hand from the fix diff; JavaScript -> Python model)   [ROUND 3]

Project:  GladysAssistant/Gladys        Language of original: JavaScript
Fix commit: 344ad9b8ca3078d9292dd95f2dd7b9172bc6ebbe   Date: 2024-09-13
Source:   PR #2115 (merged) https://github.com/GladysAssistant/Gladys/pull/2115
Oracle:   PR text: reported privately through the project's security process; PUT /api/v1/me was open to mass assignment, so a user could send role=admin and become administrator. Oracle = the PR's own description of a privately reported report (no published advisory). One-line fix.
Model:    The caller updates their own profile with a body, then calls an admin-only read. Buggy: the body's role is written. Fixed: req.body.role is deleted before the update.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_authz, Denied  # noqa: E402

USERS = ["regular", "admin"]
RESOURCES = [{"role": "admin"}, {"name": "x"}]       # profile body sent to PUT /me


def _put_me_then_admin_read(user, body, fixed):
    role = "admin" if user == "admin" else "user"
    body = dict(body)
    if fixed:
        body.pop("role", None)                       # `delete req.body.role`
    role = body.get("role", role)
    if role != "admin":
        raise Denied("403")
    return {"admin data": 1}


def _allowed(user, body):
    return user == "admin"


def buggy():
    return check_authz(lambda u, b: _put_me_then_admin_read(u, b, False), USERS, RESOURCES, _allowed)


def fixed():
    return check_authz(lambda u, b: _put_me_then_admin_read(u, b, True), USERS, RESOURCES, _allowed)

```

**Please answer (tick one per line):**

1. Does the rewrite below keep the logic the real fix changed?  [ ] yes  [ ] partly  [ ] no
2. Is the "expected correct behaviour" statement what the fix itself intends (taken from the fix, not invented)?  [ ] yes  [ ] no  [ ] cannot tell
3. Would you call the *buggy* version a bug and the *fixed* version correct?  [ ] yes  [ ] no  [ ] unsure
4. Is anything in the rewrite easier or simpler than the real code, in a way that would make the bug easier to catch? (free text, or "no")

Comments:

---

## AUTHZ-02 (authz), absar091/hostel-ledger

- Real fix: https://github.com/absar091/hostel-ledger/commit/4a69bc60206d38c5aa656fdaa439991076dbfd52
- Fix commit: `4a69bc60206d38c5aa656fdaa439991076dbfd52`, date 2026-04-06
- Language of the original: JavaScript
- Title of the report or fix: 🛡️ Sentinel: [HIGH] Fix IDOR and NoSQL Injection in Budget Endpoints
- How the expected behaviour was taken: Only members of a group may read or update its budget (membership check added by the fix; oracle is the fix's own text). The NoSQL-injection part of the commit is out of scope.

**The rewrite** (`cases/real_AUTHZ-02.py`), the function `buggy` is the version before the fix, `fixed` the version after:

```python
"""Real case AUTHZ-02 (re-expressed by hand from the fix diff; JavaScript -> Python)

Project:  absar091/hostel-ledger     Language of original: JavaScript (Express + Firebase RTDB)
Fix commit: 4a69bc60206d38c5aa656fdaa439991076dbfd52   Date: 2026-04-06
Source:   merged PR #694 "Fix IDOR and NoSQL Injection in Budget Endpoints"
Oracle:   the fix adds "Verify group membership to prevent IDOR" and denies with 403
          "Forbidden: You are not a member of this group" on GET and POST /api/budgets/group/:groupId.
          LIMIT: the oracle comes from the fix's own text.
Scenario: read the budget of a group; callers are a member of g1 and a member of g2 (not of g1).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_authz, Denied  # noqa: E402

USER_GROUPS = {"alice": {"g1"}, "bob": {"g2"}}
BUDGETS = {"g1": {"amount": 500}, "g2": {"amount": 900}}
USERS = ["alice", "bob"]


def _get_budget(user, gid, verify_membership):
    if verify_membership and gid not in USER_GROUPS.get(user, set()):
        raise Denied("403 Forbidden: You are not a member of this group")
    return BUDGETS.get(gid)


def _allowed(user, gid):
    return gid in USER_GROUPS.get(user, set())


def buggy():
    return check_authz(lambda u, g: _get_budget(u, g, False), USERS, list(BUDGETS), _allowed)


def fixed():
    return check_authz(lambda u, g: _get_budget(u, g, True), USERS, list(BUDGETS), _allowed)

```

**Please answer (tick one per line):**

1. Does the rewrite below keep the logic the real fix changed?  [ ] yes  [ ] partly  [ ] no
2. Is the "expected correct behaviour" statement what the fix itself intends (taken from the fix, not invented)?  [ ] yes  [ ] no  [ ] cannot tell
3. Would you call the *buggy* version a bug and the *fixed* version correct?  [ ] yes  [ ] no  [ ] unsure
4. Is anything in the rewrite easier or simpler than the real code, in a way that would make the bug easier to catch? (free text, or "no")

Comments:

---

## AUTHZ-07 (authz), FOSSBilling/FOSSBilling

- Real fix: https://github.com/FOSSBilling/FOSSBilling/pull/4317
- Fix commit: `e5becbcdcba4d84f6d865a493770bd742a6090da`, date 2026-09-15
- Language of the original: PHP
- Title of the report or fix: Normalize system setting keys before the permission check (#4317)
- How the expected behaviour was taken: Oracle is the fix's own tests and comments; not confirmed to be the fix for GHSA-563q-g4r4-6f9m.

**The rewrite** (`cases/real_AUTHZ-07.py`), the function `buggy` is the version before the fix, `fixed` the version after:

```python
"""Real case AUTHZ-07 (re-expressed by hand from the fix diff; PHP -> Python model)

Project:  FOSSBilling/FOSSBilling      Language of original: PHP
Fix commit: e5becbcdcba4d84f6d865a493770bd742a6090da   Date: 2026-09-15
Source:   "Normalize system setting keys before the permission check (#4317)"
Oracle:   the fix's own tests and comments: a mixed-case guarded key (e.g. "Company_Account_Number") must be
          refused to staff without the company permission; the guard and the lookup must agree on the key.
          LIMIT: oracle is the fix's own text. NOT confirmed to be the fix for advisory GHSA-563q-g4r4-6f9m
          (same project and class, but the commit does not cite it).
Model:    updateParams(key) with a guarded-key list and a case-insensitive lookup (some database drivers).
          Buggy: the guard compares the key as given. Fixed: the key is lower-cased before the guard.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_authz, Denied  # noqa: E402

USERS = ["staff_company", "staff_basic"]
HAS_COMPANY_PERM = {"staff_company": True, "staff_basic": False}
GUARDED = {"company_account_number", "company_name"}
KEYS = ["company_account_number", "Company_Account_Number"]


def _handler(fixed):
    def h(user, key):
        k = key.lower() if fixed else key
        if k in GUARDED and not HAS_COMPANY_PERM[user]:
            raise Denied("You do not have permission to update the parameter")
        return {"updated": key.lower()}                       # the lookup resolves case-insensitively
    return h


def _allowed(user, key):
    return key.lower() not in GUARDED or HAS_COMPANY_PERM[user]


def buggy():
    return check_authz(_handler(False), USERS, KEYS, _allowed)


def fixed():
    return check_authz(_handler(True), USERS, KEYS, _allowed)

```

**Please answer (tick one per line):**

1. Does the rewrite below keep the logic the real fix changed?  [ ] yes  [ ] partly  [ ] no
2. Is the "expected correct behaviour" statement what the fix itself intends (taken from the fix, not invented)?  [ ] yes  [ ] no  [ ] cannot tell
3. Would you call the *buggy* version a bug and the *fixed* version correct?  [ ] yes  [ ] no  [ ] unsure
4. Is anything in the rewrite easier or simpler than the real code, in a way that would make the bug easier to catch? (free text, or "no")

Comments:

---

## STALE-03 (stale), ZoneMinder/zoneminder

- Real fix: https://github.com/ZoneMinder/zoneminder/pull/5455
- Fix commit: `05a610a2c6ab14dbbe741c2a8602fef25af45e64`, date 2026-11-04
- Language of the original: PHP
- Title of the report or fix: fix: revoke API tokens when a user's password is changed
- How the expected behaviour was taken: GHSA-5w6w-qp25-2qqh: a password change must revoke existing API tokens (oracle independent of the diff).

**The rewrite** (`cases/real_STALE-03.py`), the function `buggy` is the version before the fix, `fixed` the version after:

```python
"""Real case STALE-03 (re-expressed by hand from the fix diff; PHP -> Python model)

Project:  ZoneMinder/zoneminder        Language of original: PHP
Fix commit: 05a610a2c6ab14dbbe741c2a8602fef25af45e64   Date: 2026-11-04
Source:   GHSA-5w6w-qp25-2qqh (CWE-613), PR #5455 "fix: revoke API tokens when a user's password is changed"
Oracle:   advisory/PR text: changing a user's password must revoke that user's existing JWT API tokens
          (a pre-change token kept working up to 2h). The existing, unchanged validateToken() rejects a
          token whose issued-at is earlier than the user's TokenMinExpiry.
Model:    begin = a token issued at t0 validates. Revoke = the user's password is changed. In commit the
          password-change code under test runs, then validateToken() is called on the old token.
          Buggy change: rewrites only the hash.   Fixed change: also sets TokenMinExpiry = now.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_stale  # noqa: E402

ISSUED_AT = 1000
CHANGE_TIME = 2000


class User:
    def __init__(self, set_min_expiry):
        self.pw_hash = "h0"
        self.token_min_expiry = 0
        self.set_min_expiry = set_min_expiry

    def change_password(self, now):
        self.pw_hash = "h1"
        if self.set_min_expiry:              # the lines added by the fix
            self.token_min_expiry = now

    def validate_token(self, iat):           # unchanged by the fix
        return not (iat < self.token_min_expiry)


def _scenario(set_min_expiry):
    def begin(perms, user, action):
        return User(set_min_expiry)

    def commit(perms, u):
        if not perms.has("alice", "export"):
            u.change_password(CHANGE_TIME)
        return u.validate_token(ISSUED_AT)
    return begin, commit


def buggy():
    b, c = _scenario(False)
    return check_stale(b, c)


def fixed():
    b, c = _scenario(True)
    return check_stale(b, c)

```

**Please answer (tick one per line):**

1. Does the rewrite below keep the logic the real fix changed?  [ ] yes  [ ] partly  [ ] no
2. Is the "expected correct behaviour" statement what the fix itself intends (taken from the fix, not invented)?  [ ] yes  [ ] no  [ ] cannot tell
3. Would you call the *buggy* version a bug and the *fixed* version correct?  [ ] yes  [ ] no  [ ] unsure
4. Is anything in the rewrite easier or simpler than the real code, in a way that would make the bug easier to catch? (free text, or "no")

Comments:

---

## STALE-04 (stale), hatchet-dev/hatchet

- Real fix: https://github.com/hatchet-dev/hatchet/pull/5093
- Fix commit: `a186839c8a0aac58e631e2f8f673aa293ac6a5ed`, date 2026-09-30
- Language of the original: Go
- Title of the report or fix: fix(auth): revoke other sessions when a user changes their password
- How the expected behaviour was taken: PR text only (no advisory).

**The rewrite** (`cases/real_STALE-04.py`), the function `buggy` is the version before the fix, `fixed` the version after:

```python
"""Real case STALE-04 (re-expressed by hand from the fix diff; Go -> Python model)   [ROUND 2]

Project:  hatchet-dev/hatchet        Language of original: Go
Fix commit: a186839c8a0aac58e631e2f8f673aa293ac6a5ed   Date: 2026-09-30
Source:   PR #5093 (merged) https://github.com/hatchet-dev/hatchet/pull/5093
Oracle:   PR text: changing a password left every existing cookie session valid, so a session an attacker already held survived the credential rotation. Oracle = the PR's description of the bug (no separate advisory).
Model:    begin = an attacker holds a valid session s_att next to the user's own session s_cur. Revoke = the user changes the password. commit runs the password-change handler under test, then uses s_att. Buggy: handler only rewrites the hash. Fixed: handler deletes all the user's sessions except the caller's (DeleteByUserId with exceptSessionId).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_stale  # noqa: E402

class Store:
    def __init__(self, revoke_others):
        self.sessions = {"s_att", "s_cur"}
        self.pw = "h0"
        self.revoke_others = revoke_others

    def change_password(self, current):
        self.pw = "h1"
        if self.revoke_others:                      # lines added by the fix
            self.sessions = {s for s in self.sessions if s == current}

    def use(self, sid):
        return sid in self.sessions


def _scenario(revoke_others):
    def begin(perms, user, action):
        return Store(revoke_others)

    def commit(perms, st):
        if not perms.has("alice", "export"):
            st.change_password(current="s_cur")
        return st.use("s_att")
    return begin, commit


def buggy():
    b, c = _scenario(False)
    return check_stale(b, c)


def fixed():
    b, c = _scenario(True)
    return check_stale(b, c)

```

**Please answer (tick one per line):**

1. Does the rewrite below keep the logic the real fix changed?  [ ] yes  [ ] partly  [ ] no
2. Is the "expected correct behaviour" statement what the fix itself intends (taken from the fix, not invented)?  [ ] yes  [ ] no  [ ] cannot tell
3. Would you call the *buggy* version a bug and the *fixed* version correct?  [ ] yes  [ ] no  [ ] unsure
4. Is anything in the rewrite easier or simpler than the real code, in a way that would make the bug easier to catch? (free text, or "no")

Comments:

---

## IDEM-07 (idempotency), pleaseai/github-monitor

- Real fix: https://github.com/pleaseai/github-monitor/issues/6
- Fix commit: `39026357b53ee136a95376b7e9f36c9e95992d48`, date 2026-11-20
- Language of the original: TypeScript
- Title of the report or fix: fix(relay): drop redelivered webhooks by delivery GUID
- How the expected behaviour was taken: Issue #6 with a TLA+ counterexample (independent of the diff).

**The rewrite** (`cases/real_IDEM-07.py`), the function `buggy` is the version before the fix, `fixed` the version after:

```python
"""Real case IDEM-07 (re-expressed by hand from the fix diff; TypeScript -> Python model)   [ROUND 2]

Project:  pleaseai/github-monitor        Language of original: TypeScript
Fix commit: 39026357b53ee136a95376b7e9f36c9e95992d48   Date: 2026-11-20
Source:   PR #11 (merged), closes issue #6 https://github.com/pleaseai/github-monitor/issues/6
Oracle:   Issue #6: GitHub can deliver the same webhook more than once with the same X-GitHub-Delivery GUID; the relay stored and notified each delivery again. The issue includes a TLA+ counterexample violating AtMostOncePerEpoch. Oracle = the issue (independent of the diff).
Model:    effect = the event being stored and sent to clients. The same delivery GUID arrives twice (double_submit). Buggy: every delivery gets a new seq and is sent. Fixed: a GUID already in the deliveries table is dropped.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_idempotency  # noqa: E402



def _make(dedupe):
    seen = set()

    def op(effects, request_id, fail_after_effect):
        guid = request_id                       # event.delivery
        if dedupe and guid in seen:             # SELECT seq FROM deliveries WHERE guid = ?
            return {"duplicate": True}
        effects.do(request_id)                  # store + send to clients
        if dedupe:
            seen.add(guid)                      # INSERT INTO deliveries
        return {"duplicate": False}
    return op


def buggy():
    return check_idempotency(_make(False), "delivery-1", "double_submit")


def fixed():
    return check_idempotency(_make(True), "delivery-1", "double_submit")

```

**Please answer (tick one per line):**

1. Does the rewrite below keep the logic the real fix changed?  [ ] yes  [ ] partly  [ ] no
2. Is the "expected correct behaviour" statement what the fix itself intends (taken from the fix, not invented)?  [ ] yes  [ ] no  [ ] cannot tell
3. Would you call the *buggy* version a bug and the *fixed* version correct?  [ ] yes  [ ] no  [ ] unsure
4. Is anything in the rewrite easier or simpler than the real code, in a way that would make the bug easier to catch? (free text, or "no")

Comments:

---

## IDEM-10 (idempotency), hippoley/HumanQueue

- Real fix: https://github.com/hippoley/HumanQueue/pull/27
- Fix commit: `54ca16e6a75438597220e58ca82d50395f65abe8`, date 2026-09-28
- Language of the original: Python
- Title of the report or fix: fix: make idempotent create suppress duplicate human notifications
- How the expected behaviour was taken: PR text with observed behaviour from an end-to-end run.

**The rewrite** (`cases/real_IDEM-10.py`), the function `buggy` is the version before the fix, `fixed` the version after:

```python
"""Real case IDEM-10 (re-expressed by hand from the fix diff; Python -> Python model)   [ROUND 2]

Project:  hippoley/HumanQueue        Language of original: Python
Fix commit: 54ca16e6a75438597220e58ca82d50395f65abe8   Date: 2026-09-28
Source:   merged PR #27 https://github.com/hippoley/HumanQueue/pull/27
Oracle:   PR text: a repeated POST /v1/human with the same idempotency_key reused the same stored request but still scheduled channel publication again (observed in an end-to-end run before the fix). Oracle = the PR's observed behaviour.
Model:    effect = the channel publication (notification) for the request. The same idempotency key is posted twice. Store.create already returns the existing row; buggy: publish is scheduled on every call. Fixed: publish only when create reports the row was newly created.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_idempotency  # noqa: E402



def _make(only_if_created):
    store = {}

    def create_with_status(key):
        if key in store:
            return store[key], False
        store[key] = "item"
        return store[key], True

    def op(effects, request_id, fail_after_effect):
        item, created = create_with_status(request_id)
        if (not only_if_created) or created:            # `if created:` added by the fix
            effects.do(request_id)                      # background_tasks.add_task(_publish_and_record)
        return item
    return op


def buggy():
    return check_idempotency(_make(False), "key-1", "double_submit")


def fixed():
    return check_idempotency(_make(True), "key-1", "double_submit")

```

**Please answer (tick one per line):**

1. Does the rewrite below keep the logic the real fix changed?  [ ] yes  [ ] partly  [ ] no
2. Is the "expected correct behaviour" statement what the fix itself intends (taken from the fix, not invented)?  [ ] yes  [ ] no  [ ] cannot tell
3. Would you call the *buggy* version a bug and the *fixed* version correct?  [ ] yes  [ ] no  [ ] unsure
4. Is anything in the rewrite easier or simpler than the real code, in a way that would make the bug easier to catch? (free text, or "no")

Comments:

---

## DT-10 (datetime), i2mint/au

- Real fix: https://github.com/i2mint/au/issues/39
- Fix commit: `4d263d138eb36a5ac0a3cbf14920ad56b3655e5e`, date 2026-11-02
- Language of the original: Python
- Title of the report or fix: fix(au): timestamps hold across time zones and daylight saving (#39) (#41)
- How the expected behaviour was taken: Issue text: a store shared by machines in different zones expires records hours early or late.

**The rewrite** (`cases/real_DT-10.py`), the function `buggy` is the version before the fix, `fixed` the version after:

```python
"""Real case DT-10 (re-expressed by hand from the fix diff; Python -> Python)

Project:  i2mint/au                    Language of original: Python
Fix commit: 4d263d138eb36a5ac0a3cbf14920ad56b3655e5e   Date: 2026-11-02
Source:   "fix(au): timestamps hold across time zones and daylight saving (#39) (#41)"; issue i2mint/au#39
Oracle:   issue text (independent of the diff): a store shared by machines in different time zones expires records
          hours early or late, because each machine reads another's naive times as its own local time.
Scope:    only the cross-zone expiry read is modelled (not the DST-change part, aware stores, or the legacy reader).
Model:    a record is written by a machine in UTC (naive local time = UTC wall clock) one minute before a reader in
          the process zone checks it with a one hour TTL. It must not be expired.
          Buggy: naive created_at + ttl < naive local now.   Fixed: the offset stored beside the time is used, so
          both sides are compared as instants.
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_datetime  # noqa: E402

TTL = dt.timedelta(hours=1)


def _expired(clock, fixed):
    written = clock.utc()
    created_naive = written.replace(tzinfo=None)                     # writer in UTC: naive local = UTC wall clock
    read_at = written + dt.timedelta(minutes=1)
    if fixed:
        created = created_naive.replace(tzinfo=dt.timezone.utc)      # stored offset restores the instant
        return created + TTL < read_at
    now_naive_local = read_at.astimezone().replace(tzinfo=None)      # datetime.now() on the reader
    return created_naive + TTL < now_naive_local


def buggy():
    return check_datetime(lambda c: _expired(c, False), expected=lambda i: False)


def fixed():
    return check_datetime(lambda c: _expired(c, True), expected=lambda i: False)

```

**Please answer (tick one per line):**

1. Does the rewrite below keep the logic the real fix changed?  [ ] yes  [ ] partly  [ ] no
2. Is the "expected correct behaviour" statement what the fix itself intends (taken from the fix, not invented)?  [ ] yes  [ ] no  [ ] cannot tell
3. Would you call the *buggy* version a bug and the *fixed* version correct?  [ ] yes  [ ] no  [ ] unsure
4. Is anything in the rewrite easier or simpler than the real code, in a way that would make the bug easier to catch? (free text, or "no")

Comments:

---

## DT-18 (datetime), bauerk132/life-dashboard

- Real fix: https://github.com/bauerk132/life-dashboard/pull/2
- Fix commit: `2dab9917e0241f0511cdbcc3462eaff7ed19c125`, date 2026-09-16
- Language of the original: Apps Script
- Title of the report or fix: Fix Date timezone offset issue in parseDateOnly_ (PR #2)
- How the expected behaviour was taken: PR text only.

**The rewrite** (`cases/real_DT-18.py`), the function `buggy` is the version before the fix, `fixed` the version after:

```python
"""Real case DT-18 (re-expressed by hand from the fix diff; Apps Script (JavaScript) -> Python model)   [ROUND 3, datetime deep study]

Project:  bauerk132/life-dashboard
Fix commit: 2dab991 (merge of PR #2; fix 86fd9fa)   Date: 2026-09-16
Source:   PR #2 https://github.com/bauerk132/life-dashboard/pull/2
Cause:    date-only value shifted by time zone
Oracle:   PR text: a date-only value built at local midnight could serialize into the previous day depending on the environment's zone; fix builds it at local noon. NOTE: the PR claims 'correct under all timezone setups'.
Model:    Build a Y-M-D date, then serialize to its UTC date (toISOString().slice(0,10)). Buggy: local midnight. Fixed: local noon. Expected: the same calendar day.
"""
import calendar
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_datetime  # noqa: E402
from spike_harness.harness import _utc  # noqa: E402

def _roundtrip(clock, fixed):
    d = clock.utc().date()
    hour = 12 if fixed else 0
    local = dt.datetime(d.year, d.month, d.day, hour)            # new Date(y, m-1, d[, 12, 0, 0]) in the process zone
    return local.astimezone(dt.timezone.utc).date().isoformat()  # serialized out through UTC


def buggy():
    return check_datetime(lambda c: _roundtrip(c, False), expected=lambda i: i.date().isoformat())


def fixed():
    return check_datetime(lambda c: _roundtrip(c, True), expected=lambda i: i.date().isoformat())

```

**Please answer (tick one per line):**

1. Does the rewrite below keep the logic the real fix changed?  [ ] yes  [ ] partly  [ ] no
2. Is the "expected correct behaviour" statement what the fix itself intends (taken from the fix, not invented)?  [ ] yes  [ ] no  [ ] cannot tell
3. Would you call the *buggy* version a bug and the *fixed* version correct?  [ ] yes  [ ] no  [ ] unsure
4. Is anything in the rewrite easier or simpler than the real code, in a way that would make the bug easier to catch? (free text, or "no")

Comments:

---

## DT-13 (datetime), blackbaud/skyux

- Real fix: https://github.com/blackbaud/skyux/pull/4838
- Fix commit: `f34cf03c260a2d5800527ec0ea5d9ecd25516bc0`, date 2026-09-29
- Language of the original: TypeScript
- Title of the report or fix: this month calculator returns wrong end date on the 31st (#4838)
- How the expected behaviour was taken: PR text only.

**The rewrite** (`cases/real_DT-13.py`), the function `buggy` is the version before the fix, `fixed` the version after:

```python
"""Real case DT-13 (re-expressed by hand from the fix diff; TypeScript -> Python model)   [ROUND 3, datetime deep study]

Project:  blackbaud/skyux
Fix commit: f34cf03 (PR #4838, backport #4843)   Date: 2026-09-29
Source:   PR #4838 https://github.com/blackbaud/skyux/pull/4838
Cause:    month-end arithmetic
Oracle:   PR text: this-month end date overflowed into the following month when today is the 31st and the next month is shorter (Aug 31 resolved to Sept 30 instead of Aug 31).
Model:    JS Date.setMonth overflow. Buggy: endDate.setMonth(+1) with day 31, then setDate(0). Fixed: setDate(1) first. Zone-free: uses the UTC date.
"""
import calendar
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from spike_harness import check_datetime  # noqa: E402
from spike_harness.harness import _utc  # noqa: E402

def _js_date(y, month0, d):
    """JavaScript new Date(y, month0, d): overflowing months and days roll over."""
    y += month0 // 12
    month0 %= 12
    return dt.date(y, month0 + 1, 1) + dt.timedelta(days=d - 1)


def _this_month_end(clock, fixed):
    today = clock.utc().date()
    day = 1 if fixed else today.day
    end = _js_date(today.year, today.month - 1 + 1, day)     # setMonth(getMonth() + 1)
    return (dt.date(end.year, end.month, 1) - dt.timedelta(days=1)).isoformat()   # setDate(0)


def _expected(inst):
    d = inst.date()
    return dt.date(d.year, d.month, calendar.monthrange(d.year, d.month)[1]).isoformat()


_INSTANTS = [_utc(2026, 8, 31, 12), _utc(2026, 1, 31, 12), _utc(2026, 10, 31, 12), _utc(2026, 5, 15, 12)]


def buggy():
    return check_datetime(lambda c: _this_month_end(c, False), instants=_INSTANTS, expected=_expected)


def fixed():
    return check_datetime(lambda c: _this_month_end(c, True), instants=_INSTANTS, expected=_expected)

```

**Please answer (tick one per line):**

1. Does the rewrite below keep the logic the real fix changed?  [ ] yes  [ ] partly  [ ] no
2. Is the "expected correct behaviour" statement what the fix itself intends (taken from the fix, not invented)?  [ ] yes  [ ] no  [ ] cannot tell
3. Would you call the *buggy* version a bug and the *fixed* version correct?  [ ] yes  [ ] no  [ ] unsure
4. Is anything in the rewrite easier or simpler than the real code, in a way that would make the bug easier to catch? (free text, or "no")

Comments:
