# How to review (no software needed)

**Time:** about 15 minutes per case, 2 to 3 hours in all. You can review fewer; say how many you did.

**What you need:** to read Python and, for most cases, one of JavaScript, TypeScript, PHP, Go, Java or Python in the original fix.
You do not run anything.

**What the cases are.** Each case is a bug that another project already found and fixed, publicly. The author's AI assistant
rewrote the logic of the fix as a very small Python model (under 70 lines), with a `buggy` function (before the fix) and a
`fixed` function (after). A small test harness then checks the two for the bug class. The harness calls
(`check_authz`, `check_stale`, `check_idempotency`, `check_datetime`) just run the model in two situations that differ in one
factor (who is calling, whether something was revoked, a retry, the time zone) and compare the results. You are **not** asked
about the harness or its verdict. You are asked whether the rewrite and the "expected behaviour" are fair.

**Steps for each case**
1. Open the "Real fix" link and read what the fix changed.
2. Read the rewrite in the pack.
3. Answer the four questions. "Partly" and "no" are useful answers; please do not soften them.
4. Fill the answer sheet.

**What is published.** Your answers are published as received, including disagreements, with your name only if you say yes.
The author will not edit them. They will be summarised in an addendum to the report and in a new version of the evidence kit.

**Disclosure.** The author is an independent researcher; the cases were selected, rewritten and scored by the author with an AI
assistant (Claude, Anthropic). You are checking that work. You are not asked to endorse the report.
