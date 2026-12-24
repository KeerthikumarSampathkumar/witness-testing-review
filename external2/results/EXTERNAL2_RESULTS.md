# Second external test: results

Run 2026-12-24 under `EXTERNAL2_PLAN.md` (sha256 `9e46c034…`, commit ddeef02) and `EXTERNAL2_PLAN_ADDENDUM1.md`, with the scripts committed in
commit e8148fe before the run. Library under test: keyed-values v0.4.2 (core.py `65fe9a52…`, pytest_plugin.py `423f0e43…`, checked in the venv).
Population: ranks 1 to 5000 of the pinned top-PyPI list (commit 59933253, file sha256 `d502e930…`, verified before the run).

## Counts (question 1: how common is the pattern?)

| Step | Number |
|---|---|
| Packages screened (ranks 1 to 5000) | 5000 (4999 fetched, 1 not found on PyPI) |
| Candidates: latest release declares cachetools, aiocache or flask-caching | 37 (cachetools 35, aiocache 2, flask-caching 1; one package declares two) |
| Skipped, already examined in the first test | 2 (litellm, dspy) |
| Declare the library but no listed decorator in non-test source (`no_pattern`) | 24 |
| Listed decorator with the default key (`default_key`) | 6 |
| Listed decorator with a custom key (read by hand) | 5 |
| Of those: same project as the first test (mlflow-skinny) | 1 |
| Of those: failed qualification rule 2 (vllm; pyjwt-key-fetcher, which also fails rule 4) | 2 |
| Of those: met rules 1, 2 and 4 but no tests at a release (acryl-datahub) | 1 |
| **Qualified** | **1 (airbyte-cdk 7.53.0)** |
| Converted | 1 |
| Target exercised by the project's own tests | yes, by 1 test (see below) |
| Alarms | 0 |
| Findings (class A or B) | 0 |

Descriptive prevalence, for this population only: 37 of 4999 fetched packages (0.74%) declare a listed cache library in their latest release,
11 of 37 use a listed decorator, 5 of 37 use it with a custom key, and 1 of 4999 was usable for this test.

## Written expectations against what happened

- At least 100 candidates: missed (37).
- At least 4 packages qualify: missed (1).
- At least 1 class A or B finding: no finding (the plan said this was the likely outcome).
- At least one package not convertible, not exercised or not runnable: yes (acryl-datahub had no tests at a release; part of airbyte's tests could not run after conversion).

## Usability bar

Not met: 1 of the 4 needed. By the plan's own wording the conclusion is "not practical on real code without more tooling".

## The one project (airbyte-cdk 7.53.0, MIT)

- **Target:** `get_new_session_token(api_url, username, password, response_key, timeout=None)` in `airbyte_cdk/sources/declarative/auth/token.py`, decorated
  with `cachetools.cached(cacheSessionTokenAuthenticator, key=_session_token_cache_key)`. The key is `hashkey(api_url, username, password, response_key)` and leaves out `timeout`.
- **Conversion:** one decorator swapped for `kv.cached(key=_session_token_cache_key)` and one import added (`ext2_airbyte_conversion.diff`). The swap drops the project's TTLCache (1000 entries, one day), as the plan's rule says.
- **Baseline (unmodified, offline):** 8 passed, 3 failed. The 3 failures call the real host `airbyte.metabaseapp.com`, which the sandbox does not allow. They are unrelated to the cache.
- **Converted, strict mode:** 5 passed, 6 failed. Three failures are the same network tests. Three are new and come from the conversion: the tests call `get_new_session_token.cache_clear()`, and `kv.cached` does not provide that method (AttributeError). That is a limit of the swap (class E), not an alarm.
- **The target was exercised by 1 test**, `test_get_new_session_token`, which passed in strict mode with no alarm. The 3 tests that would have exercised the cache behaviour most closely could not run after the swap.
- **Not an alarm:** the project has its own test, `test_session_token_cache_ignores_the_timeout`, showing that leaving `timeout` out of the key is deliberate. The omitted argument is a transport setting and is not part of the token, so even a probe would likely be class D.

## What this shows and does not show

- It shows: on a mechanical sample of the 5000 most-downloaded PyPI packages, the narrow pattern this tool can check is rare (1 usable project in 4999), and the tool as it stands cannot be dropped onto real projects without more work (for example, the decorator swap loses `cache_clear`).
- It does not show: that popular code is free of this bug class. The tool cannot see the many projects that cache without a listed library, through their own decorators, or by reading globals.
- It does not give a bug rate. There is no finding.
- Limits: one author with an AI assistant selected, converted and classified. The text search flags decorators that begin a line with `@`, so a decorator applied as `cached(...)(fn)` is missed. Only the latest release's `requires_dist` is used. Ranks above 5000 were not scanned. Acryl-datahub was rejected because no tag for 1.9.0.7 exists in the public repository; its tests at v1.9.0 were not used.

## Files

`stage1_metadata.jsonl`, `stage1_summary.json`, `stage3_log.jsonl`, `stage3_hits/`, `EXTERNAL2_LOG.csv`, `ext2_airbyte_conversion.diff`, `ext2_airbyte_baseline.log`, `ext2_airbyte_converted.log`.
