> Cập nhật phạm vi: dùng nhãn native công khai và PIA case study có bằng chứng; không gán nhãn PIA mới. Xem [scope hiện hành](../research_scope.md). Những kế hoạch gán nhãn/nhân lực bên dưới là lịch sử, không còn là workflow hiện tại.

# Native real-policy execution — plan 2026-12-14-real-data-research-plan.md

- Authorized: MAPP and OPP-115, no synthetic experimental records. Existing scenario fixtures remain isolated unit tests/history, never native experiments.
- Source check: MAPP manual confirms exhaustive per-segment annotation, [] is no practice within its two-label taxonomy. Every EN/DE nonempty-line count and one-based ID aligns with CSV.
- OPP-115 downloaded successfully from official source, ZIP CRC clean, SHA256 305ccb1dddaaab5e12f49decf8b132844eb7fd31fce284650d77213e5d3e37e2. Consolidation threshold 0.5 fixed before model results; preserve ten native categories including Other and singleton annotations.
- Ruling: Current schema cannot represent native annotations without inventing priority_review. Implement separate policy modules and CLI, reuse generic calibration/metric utilities only.
- Ruling: Group by canonical source host/URL and exact/near full document. Corporate parents not reviewed, so claim source-host/document grouping, not verified unseen-company generalization. Remove repeated target segments across groups rather than merging every policy through a short boilerplate sentence.
- Ruling: MAPP English only in main run; German is not translated or pooled. OPP native labels remain a separate task, no cross-corpus risk mapping.
- Protocol frozen in configs/policy_experiments.yaml before test evaluation: 5 outer group folds, inner 5 folds (3 fit, 1 calibration, 1 threshold); tune C by 3-fold group CV inside fit only. Seeds 42/43/44; prior, segment and observed neighbor-context variants. Both calibrated and uncalibrated have their own development thresholds; 0.5 comparison uses fixed threshold.
- Tests first: six importer tests initially failed due missing native module. Five then passed; duplicate-segment test initially conflated identical full-document grouping with repeated segments. Corrected that unit input to two genuinely different documents (label-blind grouping was correct).
- Snapshot before code changes: F:/ATBMHHHT/DT102_backups/before-native-policy-20261214. No Git repository at project root; no push in this implementation stage.

## Completed real-policy baseline stage

- Imported pinned real MAPP EN (64 policies, 3976 segments) and OPP-115 (115 policies, 3792 segments before label-blind dedup; 3760 retained). Total experimental records 7736, synthetic count 0. German and generated scenarios excluded.
- CRC/SHA256 and one-based/zero-based segment alignment verified. Download helper reuses only checked cache and refuses corrupt archives; raw inputs/full processed text ignored by Git.
- Completed 90 locked bundles: 2 native corpora x 5 outer group folds x 3 variants x 3 seeds. Original paper split differs, so no direct leaderboard reproduction claim.
- Calibrator/raw thresholds chosen only on development; every lock/development/test hash verified. Each observation has one OOF prediction per model/seed. All role source keys disjoint. This checks known grouping constraints, not every semantic/corporate-parent relation.
- Real report: 216 label/seed/mode metric rows, 36 native aggregate rows, 18 paired primary comparisons, 6 model figures; separate real-data EDA has 4 figures and label/cooccurrence/quality tables. All native labels happened to have full development support in this run; missing-support guards remain.
- Findings retained: calibrated macro native F1 context vs segment MAPP 0.6487 vs 0.6175; OPP 0.6732 vs 0.6853. Primary Third Party MAPP effect CI crosses zero; context does not consistently win. No post-test threshold or split change.
- Self-review found report bootstrap seed overwrote model seed in comparison metadata. Regression failed then passed after renaming bootstrap_seed; report was archived and rebuilt, numerical predictions/models unchanged. Independent re-review skill file is no longer installed; author review and regression evidence only, no new independent-review claim.
- Legacy file-based synthetic dataset/candidates/smoke results archived outside project; unit stubs remain isolated tests. Native experiments never use old scenario model/training paths.
- Preserved source snapshot/environment from matrix start. Added download/EDA/report helpers afterward without changing fitted model protocol. Remaining PIA-specific labels, expert controls/usability and capacity-matched encoder comparison are pending.
- User previously explicitly requested push to pth-aimy04/Privacy_Assessment_OSCAL. Remote was empty. Initialized Git main after real run; stage only source, public OSCAL reference, numeric tables and figures. No ZIP/full-text records/model artifacts. Local backup pointer ignored.
- Added Git attributes to preserve byte-pinned OSCAL/catalog/license and dependency lock on Windows checkout; staged-blob SHA256 matches local pins. Raw corpora/models excluded and credential-pattern scan passed.
