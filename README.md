# Independent review wanted: 10 small cases (about 2 to 3 hours, no software needed)

I am an independent researcher. A short write-up of the whole programme is at https://doi.org/10.5281/zenodo.25602981. I also published a report on a small testing method and an evidence kit:

- Report (all versions, resolves to the latest, version 2): https://doi.org/10.5281/zenodo.25519571
- Evidence kit (all versions, resolves to the latest, version 22): https://doi.org/10.5281/zenodo.25518214

The 10 cases to review come from the 59 cases in the first study, which are identical in kit versions 21 and 22. The Round 5 extension in version 2 (`round5/`, 5 further cases) is not part of this review. The random draw in `SAMPLING.md` used the text of the DOI 10.5281/zenodo.25519571 as its seed and was not changed.

Other material in this repository, not part of the review: `round5/` (the Round 5 extension) and `external2/` (a second external test of Keyed Values on the 5,000 most-downloaded PyPI packages; plan and scripts committed before the run; archived at https://doi.org/10.5281/zenodo.25599016).

The method ran on 59 real, already-fixed bugs. **I and an AI assistant (Claude, Anthropic) selected, rewrote and checked every one of those cases. No independent person has checked them.** That is the main weakness of the report, and it is the thing I am asking you to fix.

## What I am asking

Review 10 randomly chosen cases (the draw is explained in `SAMPLING.md`). For each, read the real fix, read my short rewrite of its logic, and answer four plain questions. You do not run anything, and you are not asked to endorse the report. Disagreement is welcome, and "partly" and "no" answers are the useful ones.

## What you need

Basic ability to read Python and one of JavaScript, TypeScript, PHP, Go or Java. About 15 minutes per case. You can do fewer than 10; just say how many. **Short on time? Even 3 cases (about 45 minutes) is useful, and so is 1. Say which ones you did.**

## How

1. Read `HOW_TO_REVIEW.md`.
2. Go through `REVIEW_PACK.md`.
3. Return `ANSWER_SHEET.md` by opening an issue on this repository.

## Status

No independent reviewer has answered yet (updated 25 December 2026). This line will be changed when someone does.

## What you get

Your answers are published as received, including disagreements. If you agree, you are credited by name or handle in a published addendum (a new version of the report and kit on Zenodo). I will not edit your answers.

## What I commit to

I will report the agreement rate honestly, including when it is low, and I will correct or withdraw any case you show to be wrong.
