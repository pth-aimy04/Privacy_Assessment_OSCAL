# Bộ hình, sơ đồ và bảng — dữ liệu thật

Hai tuyến: native MAPP/OPP-115 có nhãn xuất bản và PIA case study mô tả. Không có dữ liệu giả lập, nhãn PIA mới hoặc điều chỉnh model/ngưỡng để vẽ hình. Các giá trị được lấy từ frozen artifacts, kiểm tra hashes và khóa model.

Tổng: 27 biểu đồ khoa học, 8 sơ đồ, 20 bảng. Hình có PNG/SVG; bảng có CSV/Markdown; sơ đồ có PNG/SVG, Mermaid và graph/layout JSON. Đơn vị đếm theo nội dung, không đếm mỗi định dạng thành một hình khác.

## Đọc kết quả đúng phạm vi

- Taxonomy từng corpus tách riêng; macro = mean positive-class F1, không phải accuracy.
- Ba seeds là training repeatability; fold spread/seed std không là population CI.
- segment_wide là exploratory follow-up sau khi xem v1. Context không thắng nhất quán; equal maximum budget chưa là identical capacity.
- Brier, decision cost và F1 trả lời những câu hỏi khác nhau; sensitivity giữ r* cố định.
- Runtime là wall time, RSS sau fit không phải peak RAM; follow-up và v1 không là benchmark tốc độ chuẩn hóa.
- PIA DFD là mô hình phân tích có điều kiện, không phải traffic quan sát. Candidate controls không được chuyên gia xác nhận; residual risk/usability chưa đo.

## Tái lập

```powershell
.venv/Scripts/python.exe scripts/dt102.py build-research-pack --prepared data/processed/policies-v1 --reference results/real-policies-20261214-v1 --followup results/real-policies-capacity-20261214-v1 --audit docs/implementation/followup-20261214/followup-audit.json --case-study reports/pia-case-study-v1 --output reports/research-pack-NEW
```

Cần raw-derived records và frozen model/prediction artifacts local như README gốc; không thay chúng bằng dữ liệu dựng. Output phải mới. CLI không huấn luyện, hiệu chuẩn hoặc chọn lại ngưỡng.

## Biểu đồ

- [F01 — mapp-labels](figures/F01-mapp-labels.png): Native labels after global label-blind deduplication. Nguồn: prepared records / T02. [SVG](figures/F01-mapp-labels.svg).

- [F02 — mapp-lengths](figures/F02-mapp-lengths.png): Observed source text lengths, without truncating the reported distribution. Nguồn: prepared records. [SVG](figures/F02-mapp-lengths.svg).

- [F03 — mapp-cooccurrence](figures/F03-mapp-cooccurrence.png): Diagonal = support; segments may have multiple native labels. Nguồn: prepared records. [SVG](figures/F03-mapp-cooccurrence.svg).

- [F04 — mapp-native-comparison](figures/F04-mapp-native-comparison.png): Pooled OOF per seed; seed std is not population uncertainty. Nguồn: T05. [SVG](figures/F04-mapp-native-comparison.svg).

- [F05 — mapp-class-metrics](figures/F05-mapp-class-metrics.png): Class-wise differences; no taxonomy pooling across corpora. Nguồn: T03. [SVG](figures/F05-mapp-class-metrics.svg).

- [F06 — mapp-primary-pr](figures/F06-mapp-primary-pr.png): Primary label only, seed42, calibrated probabilities; frozen OOF. Nguồn: locked predictions. [SVG](figures/F06-mapp-primary-pr.svg).

- [F07 — mapp-raw-platt-calibration](figures/F07-mapp-raw-platt-calibration.png): Occupied bins only; no refitting or probability recalibration during plotting. Nguồn: locked predictions / T20. [SVG](figures/F07-mapp-raw-platt-calibration.svg).

- [F08 — mapp-confusion](figures/F08-mapp-confusion.png): Counts use the already locked model-specific operating points. Nguồn: T06. [SVG](figures/F08-mapp-confusion.svg).

- [F09 — mapp-locked-thresholds](figures/F09-mapp-locked-thresholds.png): Prior may have r*>1 to produce no alerts; thresholds were never selected on test. Nguồn: T09. [SVG](figures/F09-mapp-locked-thresholds.svg).

- [F10 — mapp-fold-stability](figures/F10-mapp-fold-stability.png): Five heterogeneous held-out folds; dot spread is not a confidence interval. Nguồn: T09. [SVG](figures/F10-mapp-fold-stability.svg).

- [F11 — mapp-class-errors](figures/F11-mapp-class-errors.png): Mean counts across all three seeds; no inferred causal error labels. Nguồn: T03. [SVG](figures/F11-mapp-class-errors.svg).

- [F12 — mapp-cost-sensitivity](figures/F12-mapp-cost-sensitivity.png): r* remains the original FN5:FP1 validation choice at every evaluation cost. Nguồn: T08. [SVG](figures/F12-mapp-cost-sensitivity.svg).

- [F13 — opp115-labels](figures/F13-opp115-labels.png): Native labels after global label-blind deduplication. Nguồn: prepared records / T02. [SVG](figures/F13-opp115-labels.svg).

- [F14 — opp115-lengths](figures/F14-opp115-lengths.png): Observed source text lengths, without truncating the reported distribution. Nguồn: prepared records. [SVG](figures/F14-opp115-lengths.svg).

- [F15 — opp115-cooccurrence](figures/F15-opp115-cooccurrence.png): Diagonal = support; segments may have multiple native labels. Nguồn: prepared records. [SVG](figures/F15-opp115-cooccurrence.svg).

- [F16 — opp115-native-comparison](figures/F16-opp115-native-comparison.png): Pooled OOF per seed; seed std is not population uncertainty. Nguồn: T05. [SVG](figures/F16-opp115-native-comparison.svg).

- [F17 — opp115-class-metrics](figures/F17-opp115-class-metrics.png): Class-wise differences; no taxonomy pooling across corpora. Nguồn: T03. [SVG](figures/F17-opp115-class-metrics.svg).

- [F18 — opp115-primary-pr](figures/F18-opp115-primary-pr.png): Primary label only, seed42, calibrated probabilities; frozen OOF. Nguồn: locked predictions. [SVG](figures/F18-opp115-primary-pr.svg).

- [F19 — opp115-raw-platt-calibration](figures/F19-opp115-raw-platt-calibration.png): Occupied bins only; no refitting or probability recalibration during plotting. Nguồn: locked predictions / T20. [SVG](figures/F19-opp115-raw-platt-calibration.svg).

- [F20 — opp115-confusion](figures/F20-opp115-confusion.png): Counts use the already locked model-specific operating points. Nguồn: T06. [SVG](figures/F20-opp115-confusion.svg).

- [F21 — opp115-locked-thresholds](figures/F21-opp115-locked-thresholds.png): Prior may have r*>1 to produce no alerts; thresholds were never selected on test. Nguồn: T09. [SVG](figures/F21-opp115-locked-thresholds.svg).

- [F22 — opp115-fold-stability](figures/F22-opp115-fold-stability.png): Five heterogeneous held-out folds; dot spread is not a confidence interval. Nguồn: T09. [SVG](figures/F22-opp115-fold-stability.svg).

- [F23 — opp115-class-errors](figures/F23-opp115-class-errors.png): Mean counts across all three seeds; no inferred causal error labels. Nguồn: T03. [SVG](figures/F23-opp115-class-errors.svg).

- [F24 — opp115-cost-sensitivity](figures/F24-opp115-cost-sensitivity.png): r* remains the original FN5:FP1 validation choice at every evaluation cost. Nguồn: T08. [SVG](figures/F24-opp115-cost-sensitivity.svg).

- [F25 — resources](figures/F25-resources.png): Exactly one row per bundle; wall-time conditions differ between v1 and follow-up, no speed superiority claim. Nguồn: T10. [SVG](figures/F25-resources.svg).

- [F26 — paired-effects](figures/F26-paired-effects.png): Frozen-prediction bootstrap, conditional positive support, unadjusted exploratory intervals; not confirmation on new data. Nguồn: T07. [SVG](figures/F26-paired-effects.svg).

- [F27 — calibration-brier-difference](figures/F27-calibration-brier-difference.png): Positive values favor Platt on Brier; no claim of uniform improvement. Nguồn: T03. [SVG](figures/F27-calibration-brier-difference.svg).

## Sơ đồ

- [D01 — Research design: two separate evidence tracks](diagrams/D01-research-diagram.png). Case studies are not training labels. No harm classifier, independent mapping correctness or usability measurement. [Mermaid](diagrams/D01-research-diagram.mmd).

- [D02 — Native model architecture and feature-budget control](diagrams/D02-research-diagram.png). Prior uses class priors. Targets are native categories, not risk. Equal maximum budget does not guarantee equal learned dimensions. [Mermaid](diagrams/D02-research-diagram.mmd).

- [D03 — Nested group validation and frozen operating points](diagrams/D03-research-diagram.png). 3/1/1 refers to inner group folds, not exact segment percentages. Each model/label/raw-or-Platt mode has its own development r*. [Mermaid](diagrams/D03-research-diagram.mmd).

- [D04 — Provenance and artifact traceability](diagrams/D04-research-diagram.png). Artifact hashes preserve provenance; they do not independently establish semantic correctness or deployment effectiveness. [Mermaid](diagrams/D04-research-diagram.mmd).

- [D05 — PIA analytical chain and explicit unknowns](diagrams/D05-research-diagram.png). Dashed arrows denote analyst inference, not observed harm or validated mappings. No new supervised labels are created. [Mermaid](diagrams/D05-research-diagram.mmd).

- [D06 — byod: source-grounded analytical data flows](diagrams/D06-research-diagram.png). Conditional analytical DFD, not runtime traffic. Source cases: BYOD-01 / intune-visibility:0003, BYOD-02 / intune-visibility:0032. Detailed conditions and unknowns are in T12 and the case report. [Mermaid](diagrams/D06-research-diagram.mmd).

- [D07 — video_meeting: source-grounded analytical data flows](diagrams/D07-research-diagram.png). Conditional analytical DFD, not runtime traffic. Source cases: MEET-01 / zoom-privacy:0067, MEET-02 / zoom-privacy:0075. Detailed conditions and unknowns are in T12 and the case report. [Mermaid](diagrams/D07-research-diagram.mmd).

- [D08 — cloud_storage: source-grounded analytical data flows](diagrams/D08-research-diagram.png). Conditional analytical DFD, not runtime traffic. Source cases: CLOUD-01 / dropbox-privacy:0011, CLOUD-02 / dropbox-privacy:0016. Detailed conditions and unknowns are in T12 and the case report. [Mermaid](diagrams/D08-research-diagram.mmd).

## Bảng tổng hợp và so sánh

- [T01 — Pinned native datasets; original taxonomy and retained source groups](tables/T01-datasets.md) (2 rows). [CSV](tables/T01-datasets.csv).

- [T02 — Native positive/negative segment counts after deduplication](tables/T02-label-distribution.md) (12 rows). [CSV](tables/T02-label-distribution.csv).

- [T03 — All native label metrics, all three seeds, raw/Platt; no seed selection](tables/T03-label-metrics.md) (288 rows). [CSV](tables/T03-label-metrics.csv).

- [T04 — OOF native multilabel aggregates; full supported-label coverage disclosed](tables/T04-native-aggregate.md) (48 rows). [CSV](tables/T04-native-aggregate.csv).

- [T05 — Mean and training-seed standard deviation; no population CI implied](tables/T05-model-comparison.md) (16 rows). [CSV](tables/T05-model-comparison.csv).

- [T06 — Native Third Party primary endpoints; categories differ between corpora](tables/T06-primary-label.md) (48 rows). [CSV](tables/T06-primary-label.csv).

- [T07 — Exploratory unadjusted paired source-group bootstrap, 500 resamples; no refitting](tables/T07-paired-comparisons.md) (30 rows). [CSV](tables/T07-paired-comparisons.csv).

- [T08 — FN/FP evaluation cost sensitivity; original FN5:FP1 validation r* stays fixed](tables/T08-cost-sensitivity.md) (192 rows). [CSV](tables/T08-cost-sensitivity.csv).

- [T09 — All 1,440 label/fold/model/seed/mode rows from the 120 actual bundles](tables/T09-fold-metrics.md) (1440 rows). [CSV](tables/T09-fold-metrics.csv).

- [T10 — One resource row per bundle; RSS after fit, not peak memory; v1 actual dimensions unlogged](tables/T10-runtime-and-features.md) (120 rows). [CSV](tables/T10-runtime-and-features.csv).

- [T11 — Primary label, seed42, groups with >=2 positives and negatives; not demographic fairness](tables/T11-source-group-diagnostics.md) (656 rows). [CSV](tables/T11-source-group-diagnostics.csv).

- [T12 — Selected case evidence/conditions; integrity links, not validated mapping correctness](tables/T12-case-traceability.md) (6 rows). [CSV](tables/T12-case-traceability.csv).

- [T13 — OSCAL reference controls; no implementation/effectiveness verified](tables/T13-candidate-controls.md) (17 rows). [CSV](tables/T13-candidate-controls.csv).

- [T14 — Snapshot versions/rights/status; no claim that historical sources are continuously current](tables/T14-source-inventory.md) (9 rows). [CSV](tables/T14-source-inventory.csv).

- [T15 — Matched source splits/C grid/seeds; maximum budget is not identical semantic capacity](tables/T15-method-comparison.md) (4 rows). [CSV](tables/T15-method-comparison.csv).

- [T16 — Task alignment prevents comparing classifier F1 with survey rates or structural checks](tables/T16-paper-scope-alignment.md) (4 rows). [CSV](tables/T16-paper-scope-alignment.csv).

- [T17 — Measured scope and unmeasured criteria; no proxy substitution](tables/T17-analysis-status.md) (6 rows). [CSV](tables/T17-analysis-status.csv).

- [T18 — Native label co-occurrence matrix](tables/T18-mapp-cooccurrence.md) (2 rows). [CSV](tables/T18-mapp-cooccurrence.csv).

- [T19 — Native label co-occurrence matrix](tables/T19-opp115-cooccurrence.md) (10 rows). [CSV](tables/T19-opp115-cooccurrence.csv).

- [T20 — Primary seed42 reliability: empirical occupied equal-width bins, no population CI](tables/T20-reliability-bins.md) (80 rows). [CSV](tables/T20-reliability-bins.csv).


Tham chiếu nội dung: [phạm vi](../../docs/research_scope.md), [case study](../pia-case-study-v1/README.md), [protocol native](../../docs/native_policy_protocol.md).
