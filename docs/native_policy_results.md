# Kết quả baseline trên MAPP và OPP-115 — 14/12/2026

Run: `real-policies-20261214-v1`, 90 bundles, 5 outer group folds, seeds 42/43/44. Toàn bộ 7.736 experimental records là đoạn văn bản chính sách thật có nhãn công bố. Không có 120 fixture, 9 candidate do trợ lý tạo, survey tái dựng hoặc augmentation giả lập trong run.

## Corpus và protocol

64 MAPP EN policies có 3.976 segments; 115 OPP-115 policies có 3.792 segments trước kiểm tra lặp và 3.760 sau loại 32 records lặp xuyên nhóm. MAPP dùng 2 nhãn và OPP dùng 10 nhãn riêng. Không gộp task. Annotation MAPP là consolidation của tác giả; OPP dùng union category trong bản threshold-0.5, gồm cả singleton annotations. Native labels không phải nhãn high/low risk.

Mỗi outer-train chia tiếp theo group cho fitting/tuning, Platt và chọn ngưỡng. Grid C được chọn từ group CV chỉ trong fit. Raw/Platt có r* riêng; không chỉnh theo outer-test. Cùng split cho cả ba biến thể; primary endpoint và cấu hình đã ghi trước khi xem test metrics. Xem [protocol](native_policy_protocol.md).

## Native multilabel F1, calibrated operating points

OOF là mỗi segment được dự đoán một lần khi ở outer-test, sau đó gộp 5 folds. Bảng dưới lấy trung bình ba training seeds, không lấy seed tốt nhất. Macro-F1 là trung bình positive-class F1 của nhãn native, không phải accuracy hoặc binary macro-F1.

| Corpus | Prior | TF-IDF segment | Segment + neighbor context | Labels đủ OOF coverage |
|---|---:|---:|---:|---|
| MAPP EN | 0.2321 | 0.6175 | 0.6487 | 2/2 |
| OPP-115 | 0.1933 | 0.6853 | 0.6732 | 10/10 |

Seed std gần zero trong cấu hình tuyến tính này. Điều đó không chứng minh bất định quần thể nhỏ; tham khảo group bootstrap và khác biệt outer folds. Giữ cả kết quả context kém hơn segment trên OPP, không đổi ngưỡng/split để cải thiện bảng.

## Primary Third Party label

| Corpus/model | Positive F1 | PR-AUC (average precision) | Brier |
|---|---:|---:|---:|
| MAPP segment | 0.5694 | 0.6285 | 0.0768 |
| MAPP context | 0.5854 | 0.6389 | 0.0747 |
| OPP segment | 0.7325 | 0.8638 | 0.0986 |
| OPP context | 0.7096 | 0.8599 | 0.1015 |

Paired group bootstrap cho **primary positive F1**, seed 42, context trừ segment:

- MAPP: +0.0160, CI percentile 95% khoảng [-0.0107, 0.0453]. Khoảng bao gồm 0, chưa có căn cứ khẳng định cải thiện chắc chắn.
- OPP: -0.0229, CI khoảng [-0.0393, -0.0070]. Biến thể context kém hơn trong so sánh này; đây là CI exploratory chưa điều chỉnh nhiều so sánh, không phải kết luận confirmatory vượt/thua paper.

Platt có thể đổi Brier/log loss mà không đổi F1/cost ở r* vì phép biến đổi đơn điệu giữ ordering và ngưỡng tối ưu tương ứng. Không dùng F1 không đổi để kết luận calibration vô ích. Báo cáo giữ raw và Platt riêng, mỗi loại có ngưỡng validation riêng.

## Artifact được chia sẻ và phần giữ local

[Bảng tổng hợp](../reports/real-policies-v1/aggregate_mean_std.csv), [từng nhãn/seed](../reports/real-policies-v1/oof_by_label.csv), [so sánh paired](../reports/real-policies-v1/paired_primary_comparisons.csv), [tài nguyên từng bundle](../reports/real-policies-v1/run_resources.csv), [EDA](../reports/real-policies-v1/eda/data_quality.json).

Repo chỉ đưa mã, source/experiment manifests, số liệu tổng hợp và hình. ZIP, full-text processed records, raw predictions/errors và model.joblib giữ local theo điều kiện nguồn và tránh thổi phồng repo. Có scripts download/import/run/report để tái lập.

## Chưa thể kết luận

Các corpus policy là dữ liệu lịch sử về thực hành xử lý dữ liệu nói chung, chưa phải dataset cấu hình/runtime của video meeting/BYOD/cloud. Đã có segment_wide maximum-budget follow-up ở [protocol bổ sung](capacity_followup_protocol.md). Chưa có encoder/PrivBERT comparison, kiểm soát mọi yếu tố semantic capacity, corporate-parent audit hoặc validated taxonomy transfer. PIA là [case study có bằng chứng](../reports/pia-case-study-v1/README.md), không gán nhãn mới; demographic fairness, expert control validation, observed residual risk và usability không được đo. Split khác paper benchmark, nên không so trực tiếp F1 với leaderboard hay tỷ lệ khảo sát của paper WFH.
