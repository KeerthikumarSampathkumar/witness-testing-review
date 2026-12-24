# Round 5 plan (extension of the witness-testing study): written before any search or run in this round

Written 2026-12-24 (UTC), by the researcher with Claude. Nothing in this round has been searched, converted or run.
The published result of the first study (59 cases, 59 caught, 1 false alarm) is not changed by this round. Round 5 is
reported separately and labelled as an extension written after the first study's result was known.

## Why
The first report listed two gaps: (1) datetime queries 6 and 7 were never run because the stop rule was reached at 10
cases; (2) stale grants (access wrongly DENIED after a permission is granted) could not be expressed.

## Part A: datetime queries 6 and 7
- Rules: exactly docs/RULES_datetime_deep.md and docs/RULES_COMMON.md of the evidence kit v21 (fix commit dated
  2024-01-01 to 2026-11-30, merged, about 100 changed lines at most, at most 2 cases per project, exclusion log,
  queries in order, results in returned order, first qualifying first, cases never change after scoring, each fix
  verified with git, expressibility = changing only the process time zone and/or the instant via `check_datetime`).
- Queries, in order, verbatim:
  6. GitHub fix leap year February 29 date calculation commit
  7. GitHub fix scheduled job next run wrong across DST cron commit
- Causes: leap day (query 6) and schedule or cron next run across DST (query 7), at most 2 new cases per cause,
  so at most 4 new cases. Case ids DT-21 and up. The naive-versus-aware cause stays at zero new cases.
- Search tool: WebSearch with allowed_domains = ["github.com"], mode "standard".
- Bar for this part (same as the original, scaled): caught >= 80% of the new cases rounded up, false alarms on the
  fixed versions <= 1 per 10 cases rounded up. With 4 cases that means 4 of 4 caught and at most 1 false alarm.
  With fewer than 3 cases the part is reported as a shortfall with no rate.
- The checker and its frozen files stay as in v21 (harness hash in the kit). If a case needs a harness change, the
  case is rejected as "not expressible" and logged; no harness change is made for Part A.

## Part B: stale grants (over-deny)
Definition: a permission, role or membership is granted or widened, but a stored decision (a cache entry, a token
claim, a session, a negative cache) still denies the action until something unrelated happens.
Varied factor: time between the first decision and the grant.

Checker (added to the harness before any case is converted, backward-compatible, existing functions untouched):
`check_stale_grant(decide, user="alice", action="export", grant=None, event="granted")`
- `decide(perms, user, action)` returns True if the action is allowed. It may keep its own state between calls.
- Control: with the permission present from the start, `decide` must allow (otherwise the scenario is wrong).
- Test: a fresh `decide` state; call decide with no permission (it must deny); then grant the permission
  (`grant(perms, user, action)` replaces the default `perms.grant`); call decide again; it must now allow.
  If it still denies, report a witness: "denied although the permission was granted after the first decision".
- Sanity tests written before cases (a correct version that allows after grant; a version with a never-expiring
  negative cache that must be flagged; a version whose negative cache expires by a documented time-to-live and is
  invalidated on grant, which must not be flagged). All three must give the stated result or the checker is
  fixed before any case is converted.

Cases:
- Source: GitHub fix commits, found by WebSearch (allowed_domains = ["github.com"], mode "standard") with these
  queries, in order:
  1. GitHub fix permission change not applied until user logs out and back in commit
  2. GitHub fix cached permissions not invalidated after role granted still forbidden commit
  3. GitHub fix user added to group still denied access cache not cleared commit
  4. GitHub fix negative cache denied result stays after access granted commit
  5. GitHub fix new membership not reflected until token refresh forbidden commit
- Rules: RULES_COMMON.md as above. Class definition for criterion 3: the project's text states the bug as an
  access decision that stays "denied" after a grant. Stop at 8 cases or when the five queries are used; report
  any shortfall and add no queries.
- A candidate whose denial is by design (a documented cache time-to-live with no invalidation promised) is
  rejected and logged "by design".
- Oracle: the project's issue, advisory or PR text; at least 2 of the cases should have an oracle not written by
  the fix author; if not reached, report "not met".
- Bar: caught >= 80% rounded up; false alarms on the fixed versions <= 1 per 10 cases rounded up.
- If fewer than 3 cases qualify, report: "stale-grant bugs of this kind are rare in this source", with no
  rate and no extra queries.
- If 3 to 4 qualify, report counts only and label the result "inconclusive on rate; shows expressibility".

## Reporting
- Round 5 results go in a separate file and a v2 of the report with the first study's numbers unchanged.
- All rejected candidates are logged with reasons; every case is hashed before scoring and hashes are given to the
  researcher to commit before the scorer runs, as in the fourth Keyed Values set.
- Limits repeated: one researcher with an AI assistant selects, converts and scores; cases are small Python
  models; the oracle is often the fix's own text; no independent re-score yet.
