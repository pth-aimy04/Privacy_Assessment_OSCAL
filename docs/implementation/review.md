# Independent implementation review

Read-only reviewer: collaboration task `final_review`, 08/12/2026. No Git at project root; reviewed source files and current tests directly. No Critical issues found. Reviewer confirmed standard batch data separation and honest smoke scope.

## Important findings and fix verification

1. Invalid context could become a safe rule output. Fixed with shared strict boolean/enum/nonnegative-finite checks; null remains unknown. Regression tests include boolean strings, unknown enums and invalid retention.
2. Evaluation trusted caller group IDs for bootstrap. Fixed by recomputing canonical provenance groups before prediction rows/CI; forged IDs regression.
3. Adjudicated string lacked annotation trace. Research readiness now requires distinct annotator IDs, codebook version and original-label/adjudication references. This does not authenticate human annotation.
4. Single-class macro-F1 used an implicit missing-class zero. Now null with reason; bootstrap single-class resamples are excluded and counted, conditional CI scope explicit.
5. Empty/malformed catalog accepted or crashed. Now validates root/container/ID and rejects empty controls with actionable errors.

Author additionally upgraded malformed-input quality reporting from Minor to Important because CLI must write useful diagnostics for incomplete pilot records. Fixed non-object records, invalid IDs and safe quality calculation.

RED evidence: 10 regression failures before fixes (20 existing targeted tests passed). Final GREEN evidence recorded in progress.md after full suite.

## Deferred minors

- Static report files can be rebuilt in place and do not yet have their own input-artifact hash guard. Model/threshold/test outputs remain no-overwrite; rebuild policy is documented.
- Additional targeted tests for tampered model/calibrator/training bytes, successful relock refusal and provider-only overlap are not exhaustive. Guards exist; do not claim all adversarial conditions were tested.

## Scope not judged

Scientific performance, factual source claims, human annotation authenticity, expert control relevance, usability, OOD generalization and external benchmark performance require evidence not present in the smoke run. Ruling: these remain explicitly pending, not completed or inferred from code/tests. Cost: independent research collection/review must occur before academic conclusions.
