# Round 5 results (run 2026-12-24 on the committed files; every file matched ROUND5_FROZEN.sha256 before scoring)

Plan: ROUND5_PLAN.md. Selection record and deviations: ROUND5_SELECTION.md (read it; Part A had been run once before hashing).
The first study (59 cases, 59 caught, 1 false alarm) is unchanged; Round 5 is an extension written after that result was known.

## Part A: datetime queries 6 and 7 (3 cases)
Caught 3 of 3 (2 within 3 runs); 0 false alarms on the fixed versions. Bar written in the plan (all 3 caught, at most 1 false alarm): met.
Cases: DT-21 leap day (family-tree), DT-22 and DT-23 cron next run across DST (both KiroCrew, same cause, close to one case counted twice).
Shortfall: query 6 gave 1 qualifying case, not 2 (plan allowed up to 4 in total; 3 were found).

## Part B: stale grants (2 cases)
The new checker `check_stale_grant` caught the buggy version and raised no alarm on the fixed version in both cases (STALEGRANT-01, STALEGRANT-02).
Fewer than 3 cases qualified, so, as the plan says, no rate is reported. The finding is that stale-grant fixes of this kind were rare
in this source: 2 qualifying results from 5 queries of 10 results each (most hits were revocation bugs, issues without a fix, fixes outside the
date window, or fixes too large). The two cases have the same shape, and both have the fix author's own text as the oracle.
This shows the checker can express the bug class; it does not show a catch rate.

## What this does and does not show
- The harness gap is closed in the narrow sense: a stale-grant bug can now be written and caught.
- It is not evidence of a rate for stale grants, and 3 datetime cases (two near-duplicates) add little to the 59.
- Same limits as before: one researcher with an AI assistant selected, converted and scored; small Python models; oracles from the fixes' own text; no independent re-score.
