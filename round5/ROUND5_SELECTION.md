# Round 5: selection record and deviations (written 2026-12-24, before the Round 5 cases were committed or scored by the committed scorer)

Plan: round5/ROUND5_PLAN.md (sha256 35911345ddbd29540ea88563b598eb6f75d164431c47dba4e010a1bd17ac8e3d), committed before any search.

## What was run, in order
1. Checker `check_stale_grant` added to the harness (backward-compatible). Sanity tests written before any case and passed (TEST_OUTPUT_stale_grant.txt).
   The 59 earlier cases were re-scored with the extended harness: identical results (REGRESSION_CHECK_59.txt).
2. The seven plan queries were run with WebSearch (allowed_domains github.com, mode standard), once each, in order.
3. Candidates were checked in returned order. Each fix commit was located with git in a blobless clone of the default branch (or, where the
   merge commit was not in the cloned history, the PR head was fetched). Rejections are in EXCLUDED_ROUND5.csv (69 rows incl. header).
4. Cases were written by hand from the fix diffs (Part B models were checked WITHOUT the checker before this record).

## Outcome of selection
- Part A: 3 cases: DT-21 (leap day, family-tree), DT-22 and DT-23 (cron next run across DST, both from KiroCrew; same cause and same underlying
  behaviour, so they are close to one case counted twice). Query 6 produced one qualifying case, not two.
- Part B: 2 cases: STALEGRANT-01 (shuushuu-api), STALEGRANT-02 (artifact-keeper). Fewer than 3, so, as the plan says, no rate is claimed:
  the finding is that stale-grant fixes of this kind are rare in this source (2 of 5 queries x 10 results). The two cases are the same shape.

## Deviations and things to know (please read)
- **Part A was run once before it was hashed.** While checking that the three Part A case files load, I ran buggy() and fixed() on each once.
  All three were caught, with no false alarm on the fixed versions. Before that run I had changed DT-22 and DT-23 so their oracle is
  independent of the model (the first drafts used the fixed model as the oracle); no file was changed after the run. So for Part A the commit
  time proves the files did not change after the result was seen, not that they were fixed before it. Part B was not run before hashing.
- The fetch tool was rate-limited, so fix dates and merge status come from git and from the search-result text. For some rejected rows only
  the search text was read (marked "not read in git" in the log).
- "Outside the window" for several PRs uses the PR head commit date; the merge date is the same or later.
- Rows whose merged fix commit could not be found in the cloned history (StarRocks, jumpserver, hermes-agent, tinyflows, langstage-hermes and
  others) were rejected as unverifiable with git. This is a limit of my tooling and may have excluded real cases.
- The cron double shift in DT-22 and DT-23 is modelled from the PR text (a croniter 2 behaviour), not by running croniter.
- DT-21 uses UTC only, because the bug depends on the year, not the time zone; the others use the harness default zones.
- Oracles are the fix authors' own PR text in all five cases. None has an oracle independent of the fix author (plan wanted at least 2 for Part B: not met).
- One researcher with an AI assistant selected, converted and scored; no independent re-score.
