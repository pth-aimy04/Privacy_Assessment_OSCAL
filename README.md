# DT102 — Nghiên cứu privacy trên dữ liệu chính sách thật

Phạm vi đề tài: video meeting, BYOD và cloud storage. Bước hiện tại huấn luyện **nhận diện thực hành dữ liệu từ MAPP EN và OPP-115**, sau đó mới phát triển corpus PIA đúng miền. Không có giao diện web/server. **Không dùng dữ liệu giả lập cho thực nghiệm nghiên cứu.**

## Dữ liệu và nhiệm vụ

| Corpus | Tài liệu | Đoạn trước loại lặp | Đoạn giữ lại | Nhãn gốc |
|---|---:|---:|---:|---|
| MAPP English v1.0 | 64 | 3.976 | 3.976 | First Party, Third Party |
| OPP-115 v1.0 | 115 | 3.792 | 3.760 | 10 category gốc, gồm Other |

Hai ZIP từ nguồn [Usable Privacy](https://www.usableprivacy.org/data/) được khóa SHA256 và kiểm tra CRC. Dữ liệu người gán nhãn đã xuất bản, không phải nhãn do trợ lý hoặc rules tạo. Dữ liệu lịch sử 2016/2022 không đại diện cấu hình dịch vụ hiện hành năm 2026. Nhãn native là sự hiện diện của thực hành xử lý dữ liệu, **không phải nhãn an toàn/nguy hiểm hay xác suất tổn hại**.

MAPP German không đưa vào run tiếng Anh. OPP chọn trước consolidation threshold-0.5-overlap-similarity; giữ singleton annotations và 10 nhãn gốc, không tự đổi thành taxonomy của benchmark khác. 120 fixture cũ và 9 tình huống do trợ lý tạo không nằm trong dữ liệu thực nghiệm này.

## Môi trường

Đã sử dụng Windows/Python 3.13.2. Chạy từ thư mục gốc dự án:

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.lock.txt
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe -m pytest -q
```

Unit tests có archive stubs để kiểm tra parser/lỗi đầu vào; chúng không được chuyển thành dữ liệu huấn luyện. Test tích hợp native đọc archive thực khi có local; nếu chưa tải thì báo skip, tuyệt đối không thay bằng mock dataset. Một số test legacy kiểm tra mã cũ vẫn tồn tại để hồi quy, không xuất scientific results.

## Chạy từ nguồn thật

```powershell
# Tải hai ZIP chính thức hoặc xác minh cache bằng SHA256 + CRC.
.venv/Scripts/python.exe scripts/dt102.py download-policies --output data/raw/external/2026-12-14

# Import nhãn gốc, kiểm tra căn chỉnh, grouping và duplicate audit.
.venv/Scripts/python.exe scripts/dt102.py prepare-policies --mapp data/raw/external/2026-12-14/MAPP_Corpus.zip --opp data/raw/external/2026-12-14/OPP-115_v1_0.zip --output data/processed/policies-v1

# Run ID phải mới. Lệnh không có chế độ smoke hoặc fallback giả lập.
.venv/Scripts/python.exe scripts/dt102.py run-policies --prepared data/processed/policies-v1 --config configs/policy_experiments.yaml --output results/real-policies-local-001

# Report bất biến: không ghi đè thư mục report đã tồn tại.
.venv/Scripts/python.exe scripts/dt102.py report-policies --experiment results/real-policies-local-001

# EDA và chất lượng nhãn/độ dài/cooccurrence, không dùng dữ liệu giả lập.
.venv/Scripts/python.exe scripts/dt102.py policy-eda --prepared data/processed/policies-v1 --output reports/local-real-eda-001
```

Nếu `policies-v1` đã có, dùng đường dẫn version mới hoặc sử dụng kết quả chuẩn bị hiện có; không ghi đè. Download mismatch phải được điều tra, không sửa pin để chạy tiếp. Archive readme có điều kiện research/teaching/scholarship, attribution/noncommercial và yêu cầu trích bài. Raw/full-text processed data được ignore khỏi Git; không tự cấp quyền phân phối lại.

## Thiết kế thực nghiệm

- Hai corpus là hai nhiệm vụ nhãn riêng, không gộp thành risk dataset.
- Group theo host/URL và exact/near full document; loại target segment lặp xuyên nhóm. Đây chưa phải corporate-parent audit hoặc bảo đảm loại hết semantic paraphrase.
- Five outer group folds; mỗi outer-train có five inner folds: 3 fit/tuning, 1 calibration, 1 chọn ngưỡng.
- C grid [0.1,1,10] được chọn bằng 3-fold group CV chỉ trong fit; vocabulary của mỗi tuning fold học riêng từ train.
- Seeds 42/43/44; prior, TF-IDF segment và segment + observed neighboring text. Context có nhiều feature hơn, xem giới hạn capacity trong protocol.
- Platt fit trên calibration. Raw/Platt có r* riêng, chi phí FN:FP=5:1 chốt trước; model, calibrator và ngưỡng khóa trước outer test.
- Nhãn hiếm không đủ class support báo unavailable/coverage, không tạo ngưỡng giả. Bộ ngưỡng 0.5 là đối chiếu cố định.

Xem [protocol chi tiết](docs/native_policy_protocol.md). Run này không dùng split chuẩn paper nên không so trực tiếp leaderboard F1; chưa có encoder/PrivBERT hoặc claim vượt paper.

## Artifact

Run local hiện tại: `results/real-policies-20261214-v1`.

- `manifest.json`, `splits.json`, `environment.json`, `code_snapshot/`: nguồn, config/split/record hashes, môi trường và source snapshot.
- `<corpus>/fold-<n>/<variant>/seed-<n>/model/`: bundle model/calibrator và locked thresholds.
- `test/`: raw predictions, metric từng label và lock checksum.
- `events.jsonl`, `fold_metrics.csv`: toàn bộ 90 bundles, không chọn seed đẹp.
- `report/oof_by_label.csv`: F1, PR-AUC, Brier, log loss, ECE, cost và coverage.
- `oof_native_aggregate.csv`, `aggregate_mean_std.csv`: macro/micro multilabel trên labels đủ coverage; báo số labels thay vì giấu lớp hiếm.
- `paired_primary_comparisons.csv`: paired group bootstrap cho nhãn Third Party, CI exploratory không p-value confirmatory.
- `errors.csv`, `run_resources.csv`, PR/calibration/ablation PNGs và report manifest.

Chỉ nạp artifact joblib do nhóm tạo/tin cậy. Kết quả/models/raw corpora giữ local; repo mã chỉ chứa manifest/tài liệu dẫn xuất được phép.

## OSCAL và phần PIA

`data/knowledge/oscal/` giữ catalog NIST 5.2.0, 1.196 control IDs, LICENSE và checksum. Xác minh bằng:

```powershell
.venv/Scripts/python.exe scripts/dt102.py prepare-oscal
```

OSCAL không là tập nhãn huấn luyện. Native benchmark chưa chứng minh threat/control coverage, residual risk, usability hay privacy thực tế của video meeting/BYOD/cloud. Cần thu thập hồ sơ PIA thật và người rà soát độc lập cho các phần đó; không suy từ F1 policy classification.

## Tài liệu

- [Tiến độ khắc phục phần thiếu trước khi làm hình/bảng](docs/research_completion.md).
- [Hướng dẫn gán nhãn độc lập: 20 pilot, 257 main](docs/independent_annotation_walkthrough.md).
- [Đối chứng capacity và audit bổ sung](docs/capacity_followup_protocol.md), [corpus PIA thực](docs/pia_evidence_protocol.md), [codebook review](docs/pia_review_codebook.md).

- [Nguồn dữ liệu thật](docs/real_data_sources_2026-12-14.md), [kế hoạch](docs/superpowers/plans/2026-12-14-real-data-research-plan.md).
- [Protocol native và giới hạn](docs/native_policy_protocol.md), [tiến độ native](docs/implementation/native-policy-progress.md).
- [Kết quả thật và giới hạn diễn giải](docs/native_policy_results.md), [bảng/hình tổng hợp](reports/real-policies-v1/README.md).
- [Phiếu paper WFH](docs/paper_replication.md), [khoảng trống/RQ](docs/literature_gaps.md).
- [Gán nhãn corpus PIA mới](docs/annotation_protocol.md), [data card](docs/data_card.md).

Mã/kết quả demo cũ có bản sao ngoài project, đường dẫn local trong docs/implementation/backup.json (không đưa lên Git). Repo đích người dùng cung cấp: https://github.com/pth-aimy04/Privacy_Assessment_OSCAL. Chỉ mã, manifest và bảng/hình tổng hợp được chuẩn bị để push; không đưa raw corpora hoặc model artifacts lên Git. Không thao tác trên tài khoản/thiết bị hoặc hệ thống thật của người khác.
