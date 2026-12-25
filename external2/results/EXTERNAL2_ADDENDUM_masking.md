# Addendum to the second external test (external2)

Written 2026-12-25, after the original results. The original results file is left as published.

`results/EXTERNAL2_RESULTS.md` reports "Alarms: 0". That is accurate for the one test that exercised the target and ran to the end (`test_get_new_session_token`, no finding). It is **incomplete** for `test_session_token_cache_ignores_the_timeout`: in strict mode that test failed on its own call-count assertion first, so any finding on it would have been hidden. Keyed Values 0.6.0 in deferred mode, which removes that masking, reports one finding there: the key leaves out `timeout`. The file already classifies this omission as deliberate (class D, the project's own test documents it), so the classification stands. Read "Alarms: 0" as "0 alarms shown; 1 deliberate omission masked by a call-count assertion". See `evaluation/v06/RESULTS_v06.md` in the keyed-values repository.
