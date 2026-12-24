# Addendum 1 to EXTERNAL2_PLAN.md: clarifications and scripts

Written 2026-12-24, after the plan was committed (commit ddeef02) and BEFORE any package of the population was fetched, opened or searched.
No result has been seen. Nothing in the plan is changed; these items resolve readings I had not made explicit.

1. **Hand-read limit.** The limit "60 candidates read by hand" counts candidates for which the text search finds at least one hit
   (a use of a listed decorator) that needs reading. A candidate with no hit (`no_pattern`) is not read and does not count toward the 60.
   Stages 1 to 3 otherwise run in rank order as written.
2. **Exclusion list.** `excluded_already_examined.txt` lists the normalised PyPI names derived from the first test's `EXTERNAL_LOG.csv`
   (the 40 listed packages, mlflow, apache-superset, dspy and the cache libraries that log rejected). A candidate on it is logged `already_examined`.
3. **Scripts.** `stage1_screen.py` (stage 1) and `stage23_fetch_search.py` (stages 2 and 3) are hashed in `EXTERNAL2_SCRIPTS.sha256` and committed before they are run.
   The automatic class in stage 3 (`no_pattern`, `default_key`, `needs_hand_read`) is only a suggestion; the hand read decides, and every
   hand decision is logged with its reason.
4. **Sdist checks.** An sdist is accepted only if its sha256 equals the value in the PyPI JSON. Archives with paths outside their folder are refused.
5. **Qualification limit.** The run stops at 8 qualified packages, as in the plan; stage 3 may find more candidates than that, and
   hand reading then proceeds in rank order until the stop rule is reached.
