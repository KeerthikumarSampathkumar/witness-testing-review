# How the 10 cases were chosen

Written before any reviewer saw the cases.

- Rule: draw at random, within each bug class, from the 59 cases in the evidence kit
  (https://doi.org/10.5281/zenodo.25518215): authorization 3 of 15, stale permission 2 of 14,
  idempotency 2 of 10, date-time 3 of 20.
- Random seed: the sha256 of the text `10.5281/zenodo.25519571` (the DOI of the report), read as a number, used with
  Python's `random.Random(...).sample`, classes in the order above, case IDs in sorted order.
  The DOI was issued by Zenodo after the cases were fixed, so the author did not choose the seed to favour any case.
- Chosen: AUTHZ-12, AUTHZ-02, AUTHZ-07, STALE-03, STALE-04, IDEM-07, IDEM-10, DT-10, DT-18, DT-13
- Nothing was dropped or swapped after the draw. The sample happens to contain DT-18, the one case where the tool
  raised a false alarm on the fixed version; that was not chosen on purpose.
