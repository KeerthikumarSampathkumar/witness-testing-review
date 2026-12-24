# Second external test: Keyed Values 0.4.2 on real Python code, sourced by a mechanical list

Written 2026-12-24, before any package on the list below was looked at, downloaded or searched.
This file is frozen by hash (`EXTERNAL2_PLAN.sha256`) and committed to a public repository before the run.
It is never edited after hashing. Changes go in numbered addenda, each with a reason and a statement
of whether it was written before or after which result was seen.

## 1. Question

Two questions, in this order:

1. **How common is the pattern?** Among popular PyPI packages that declare a dependency on a cache
   library, how many use a custom cache key function that leaves an argument out, on a function that
   takes a caller-like argument? The first external test found 1 qualifying project among 32 downloaded,
   from a list I chose from memory. That says nothing about prevalence. This test samples mechanically.
2. **Does Keyed Values 0.4.2 find a cache whose key leaves out something the value depends on,** when run
   on the unmodified logic of projects I did not write?

Question 1 can be answered even if question 2 finds nothing.

## 2. What the method can and cannot see (carried over, stated before looking)

Keyed Values only sees inputs that reach the cached function through its arguments or through
`kv.read` / `kv.source` / `kv.track`. It CAN flag a cached function that receives an object
(request, user, tenant, config, session) and reads part of it while the project's custom key leaves that
part out. It CANNOT see reads of plain globals, context variables, thread locals, environment variables or
database state. A negative result speaks only for the target class below.

## 3. Sourcing (mechanical, no list from memory)

Library under test: `keyed-values` tag `v0.4.2`, commit `a7b6e3f25e6b0498737cd921dc8874a0f3da3eff`, with the same
pinned core files as the first external plan (`core.py` sha256 `65fe9a52e513290d923a9377a8c6177ed58d904f9b4b11f67250292a2d5192b1`,
`__init__.py` `2003f68e63d333f879529f2a292989e4c24a3bd567044d75215fe0100d888fb0`).

**Population.** The list `top-pypi-packages-30-days.min.json` from `github.com/hugovk/top-pypi-packages`,
commit `59933253cae12571f75535600e0cbfe39f02562b` (list dated 2026-12-01), file sha256
`d502e930718526669932733ad284d921e2bcd6b315148c810382a9d20113c9e0`. Ranks 1 to 5000 by 30-day download count,
in rank order. (Ranks above 5000 are not scanned: this is a time budget, not a judgement.)

**Excluded in advance.** Every package or project already examined in the first external test
(`EXTERNAL_LOG.csv` of the evidence kit, including mlflow, apache-superset and dspy) is skipped and logged `already_examined`.

**Stage 1, metadata screen.** For each package in the range, fetch `https://pypi.org/pypi/<name>/json` once and record
the latest release version, its upload date and its `requires_dist`. A package is a **candidate** if any
`requires_dist` entry (extras included) names `cachetools`, `aiocache`, `flask-caching` or `Flask-Caching`
(case and underscore-insensitive). The counts of packages screened, fetched and failed, and candidates found, are reported.

**Stage 2, source download.** For each candidate in rank order, download the sdist named in that JSON
(`packagetype: sdist`) directly, check its sha256 against the JSON, unpack it. No build step. A candidate with no sdist is
logged `no_sdist` and counts as looked at.

**Stage 3, pattern search.** In non-test source (exclude `tests/`, `test/`, `testing/`, `*_test.py`, `test_*.py`, `conftest.py`),
find a use of `cachetools.cached` / `cachetools.cachedmethod` with `key=`, `aiocache.cached` / `aiocache.multi_cached` with `key_builder=`,
or `flask_caching` `cached(make_cache_key=...)` / `memoize` with a custom key function. A text search for `cachetools`, `aiocache`,
`flask_caching` followed by a hand read decides. A package with a listed decorator but a default key is `default_key`.
A package with none is `no_pattern`.

**Stage 4, qualification.** A package with a custom key qualifies only if ALL hold:
1. The key function leaves at least one argument, or part of one, out of the key.
2. The decorated function takes a request-, user-, tenant-, account-, session-, config- or context-like argument (by name or type).
3. A pytest suite exists in the sdist (or at the release tag in the project's public repository) and installs and runs offline in the sandbox.
4. The newest release is dated on or after 2025-01-01 and the licence is open source.

At most 1 target function per package (first qualifying one in file path order).

**Limits.** Stop when 8 packages have qualified, or when 60 candidates have been read by hand, or when the 5000 ranks and
all candidates are exhausted, whichever comes first. Candidates are read in rank order. A package too large to install
or run is logged `not_runnable` and counts as looked at. Unused budget is not carried to other sources.

## 4. Procedure per qualified project

1. Record version, sdist sha256 and (if used) the repository commit. Do not change any logic.
2. Convert mechanically: replace the cache decorator on the target function with `kv.cached(key=<the same key function>)`,
   change nothing else except the import. Save the diff. If this cannot be done mechanically, log `not_convertible` (this counts as data).
3. Run the project's own tests with `pytest --keyed-values=strict`. Record how many tests exercised the target.
4. If none did, log `not_exercised`. One probe call may be added and labelled `probe`; a probe never counts toward the headline.
5. Every alarm is classified (section 5) using a reproduction that does NOT use Keyed Values: call the project's own unmodified
   cache twice with inputs that differ only in the flagged part.

## 5. Outcome classes (fixed before running)

- **A confirmed leak:** the unmodified cache returns one caller's result to another, and the project's real entry point can reach it,
  shown by a script that does not use Keyed Values.
- **B confirmed wrong result:** as A, without cross-caller exposure (a stale or wrong value only).
- **C unreachable:** the flagged input is constant or cannot differ in real use.
- **D benign:** the flagged input provably cannot change the result.
- **E tool artefact:** caused by my conversion or by a Keyed Values limitation.
- **F plausible, not shown reachable:** the wrong cached value is real on the helper, but not reachable through ordinary inputs
  (this class was added after the first test's alarm and is part of this plan from the start).

Only A and B are findings. "Reported" means written up and sent; "confirmed by maintainer" only when they say so.

## 6. Written expectations (my estimates, not data; written before running)

- At least 100 of the 5000 packages are candidates (declare a listed cache library): about 80% likely.
- At least 4 packages qualify (usability bar below): about 55% likely.
- At least 1 class A or B finding: at most 10% likely. Most likely outcome: 0 findings.
- At least one package is `not_convertible`, `not_exercised` or `not_runnable`: about 90% likely.

## 7. Usability bar, prevalence report and stop rules

- **Usability bar:** at least 4 qualified packages are converted and have the target exercised by their own tests. If fewer,
  the conclusion is "not practical on real code without more tooling", reported as a result.
- **Prevalence report (question 1):** the funnel is reported as counts: packages screened, candidates, sdists downloaded,
  `default_key`, `no_pattern`, custom key, qualified. These counts are descriptive for the stated population only.
- **No discovery bar.** Finding none is a valid result.

## 8. Disclosure and conduct

- Only the project's own code, run locally. No testing of live services, no contact with deployments.
- An alarm is never sent to a maintainer. A class A or B finding with a reproduction is, after checking the project's
  issue tracker for an existing report and its security policy.
- A class A finding, or any with possible data exposure, goes to the project's private security channel first
  (SECURITY.md or a GitHub private advisory). No public issue, post or write-up for 90 days or until a fix, whichever is first.
  The owner of this research sends reports; I draft them.
- Class B findings may go in a normal issue with a minimal reproduction. Class F is not filed.
- Nothing is called a bug in any write-up until it is class A or B with a reproduction.

## 9. What was seen before this plan was written (disclosure)

- The first external test (40 packages chosen from memory; 1 qualified: mlflow) and its log.
- To check that this sourcing is possible, I confirmed that the list repository clones and that the PyPI JSON endpoint answers
  for one package (`cachetools`). I looked at the first three rows of the list (boto3, packaging, typing-extensions) and the total
  row count (15000). I looked at no package's `requires_dist`, source or tests for this test.

## 10. Reporting (fixed now)

The report states every count in section 7, every rejected candidate with its reason, every limit in section 2, the biases below, and that one
author with an AI assistant selected, converted and classified.

Known biases, stated before use: the population is popular packages (downloads), which are mostly libraries and tooling, not web applications;
packages that use caching without declaring a listed library, or through their own decorators, are not found; `requires_dist` shows only
the latest release; vendored copies are invisible; one author reads the qualification rules.

## 11. Amendments

Amendments are addenda `EXTERNAL2_PLAN_ADDENDUM<N>.md`, hashed on creation, each stating what changed, why, and whether it was written before or after which result was seen.
Scripts used for stages 1 to 3 are written after this plan, hashed and committed before they are run.
