# SDD ledger — plan: docs/superpowers/plans/2026-12-08-dt102-research-migration.md

## Decisions and progress

- Ruling: No project Git repository exists. Implement in the authorized project directory using a verified full backup, not a new worktree or automatic Git initialization. Cost: recovery is file-based; backup location and hashes are in backup.json and backup-inventory.json outside the project.
- Pre-flight Task 1→2: rule baseline will consume canonical catalog IDs; shared code moves to src/dt102, UI imports are removed.
- Pre-flight Task 3→4→5: record IDs, group IDs and immutable split manifests flow through training and calibration; test is never an argument to fitting functions.
- Ruling: Human-independent annotation and usability evaluation cannot be manufactured by code. Implement guarded research infrastructure and synthetic smoke tests now; mark scientific runs, expert review, advanced model feasibility and external benchmarking pending. Cost: no empirical research conclusions yet.
- Ruling: Use an isolated .venv and pip freeze from verified packages; do not uninstall packages from the user's global Python. Cost: global Streamlit remains installed but is no longer a project dependency.

## Verified implementation status

- Backup: 298 original files verified by SHA256 before retirement. Original files and full upstream clone are outside the project; pointer is backup.json.
- Ruling: Bulk recursive deletion was rejected by automatic approval review (generic blocked-by-policy result). Used checked, reversible native PowerShell moves into the verified backup instead. Cost: backup uses more disk; active project is clean and recovery remains possible.
- Task 1: complete for cleanup and rule baseline — Streamlit entrypoint/dependency removed, useful legacy metadata preserved as unreviewed candidates, VM02 fixed, obsolete tests retired. Initial RED: 18 missing-module failures; baseline/catalog/dataset suite then 18 PASS.
- Task 2: complete for pinned local source and cache verification — OSCAL 5.2.0, 1196 IDs, catalog and license SHA256 in manifest; full clone retired. Online first-download path still requires a separate network check, no fresh network download claimed.
- Task 3: infrastructure implemented; research annotation pending. Schema, unknown handling, transitive groups, split guards, quality report, source table and pilot protocol exist. No human-independent labels manufactured.
- Task 4: infrastructure implemented; research training pending. RED: training/calibration/evaluation APIs missing; GREEN: 26 tests. Linear baselines/context model run on synthetic fixtures only; advanced model and external benchmark remain pending.
- Task 5: infrastructure implemented; test guards lock threshold, reject overlap and refuse overwrite. Full smoke matrix: 5 variants x 3 seeds, no seed selection. Human-data evaluation, OOD, paired inference and richer ablation pending.
- Task 6: documentation/static reporting implemented; usability/control validation and final academic report pending. Full suite: 30 PASS; pip check clean; smoke report: 15 rows, 4 figures, explicitly labelled synthetic smoke only.
- Ruling: Use one CLI scripts/dt102.py with subcommands rather than seven thin wrapper files. Cost: one argument parser to maintain; no copied experiment logic.
- Ruling: Use conservative source grouping and a guarded 10-fold allocation for 60/10/10/10/10. Do not auto-change split or use test to find a favorable split. Cost: small pilot may be rejected until a pre-approved CV protocol or more independent groups is available.
- Ruling: Linear context model first; no neural/multitask claim before independent pilot and feasibility evidence. Cost: advanced architecture is deferred and must not appear as completed contribution.
- Final independent review: requested via requesting-code-review skill, read-only reviewer; findings pending.

## Final fix pass and verification

- Fresh network download of the pinned catalog and license succeeded in a temporary directory: 5.2.0 / 1196 IDs / expected SHA256. Temporary source check did not change the project pin.
- Final: fixed invalid context → safe rule decision — boolean-string/enum/negative-retention regression tests RED→GREEN.
- Final: fixed bootstrap trusting caller groups — forged-group test RED→GREEN; evaluator recomputes canonical groups.
- Final: fixed missing annotation trace — research readiness requires distinct annotators, adjudicator/codebook and original/adjudication references; regression RED→GREEN.
- Final: fixed single-class macro-F1 convention — null/reason, valid/skipped bootstrap counts and conditional CI; regression RED→GREEN.
- Final: fixed malformed/empty catalog handling — root/container/ID validation and empty rejection; regressions RED→GREEN.
- Final: fixed malformed quality-report crash (upgraded from Minor to Important because incomplete pilot diagnostics are required) — non-object/invalid-ID tests RED→GREEN.
- Full fix verification: 43 tests passed. Final fresh verification commands/results are recorded in verification.json.
- Final: minor (deferred): static reports can rebuild in place without a separate input-hash guard; locked model/test outputs remain no-overwrite. Cost: preserve inputs and manifests when rebuilding reports.
- Final: minor (deferred): additional adversarial tests for tampered artifacts, relocking after success and provider-only overlap are not exhaustive. Cost: remaining negative-test coverage should be expanded before real deployment; this is a research pipeline.
- Final: Ruling: reviewer did not judge scientific performance, source factual claims, annotation authenticity, control relevance, usability, OOD or external benchmarks. Keep all as independently evidenced work pending, never inferred from smoke scores. Cost: research contributions are not yet empirically established.
- Finish: no Git repository/branch exists, so no merge/PR or worktree cleanup applies; keep authorized changes in the shared project directory.

## Real-data audit and revised plan — 2026-12-14

- User requested real sources and a plan without simulation. Read current schema/data and checked official sources. No new training, no fabricated labels and no Git push in this planning turn.
- Confirmed publisher Data Availability: original DT102 participant data cannot be shared publicly for ethics/privacy reasons.
- Downloaded/CRC-checked MAPP (155 policies/annotation files), and PrivacySpy index/rubric/products (269 profiles/12 dimensions). Saved raw locally, SHA256 manifest and archive/schema inspection; excluded raw external directory from Git.
- Full OPP-115/PolicyIE download did not complete in the first slow batch; stopped that process. Official links verified, no claim of local availability. No executing third-party preprocessing scripts.
- Found actual public PIA documents (FTC M365, DOL Cloud Services, UBC video guidelines) and current Zoom/Intune/Dropbox sources. Detailed status/rights/date caveats in docs/real_data_sources_2026-12-14.md.
- Important audit finding: PrivacySpy ratings for core providers are old (2020–2021); MAPP categories are data-practice annotations, not high/low risk. Do not propagate either into 2026 risk ground truth.
- Revised plan: native-label real policy benchmark + separately reviewed real DT102 PIA evidence corpus + OSCAL knowledge reference. Current code must gain native task/importer support before any scientific training on these sources.
- Tests not rerun: this turn changed documentation, source-audit artifacts and .gitignore only. No new code/test passing claim.
