# DT102 — Nhận diện thực hành dữ liệu và case study PIA có bằng chứng

Dự án nghiên cứu dùng **nhãn công khai sẵn có của MAPP English/OPP-115** để nhận diện category xử lý dữ liệu. Phần video meeting, BYOD và cloud storage là **case study mô tả có nguồn**, không tự gán nhãn mới hoặc huấn luyện priority/risk classifier. Không có web app/Streamlit, không dùng dữ liệu giả lập trong thực nghiệm.

Phạm vi chính thức: [research scope](docs/research_scope.md), cấu hình máy đọc được [research_scope.json](configs/research_scope.json). Quy trình gán nhãn trước đây đã ngừng; không cần reviewer hoặc kappa để chạy pipeline hiện tại. Việc không đánh giá usability/độ đúng mapping độc lập được công bố như giới hạn, không coi là tiêu chí đã đạt.

## Dữ liệu thực nghiệm

- MAPP English v1.0: 64 policies, 3.976 segments, hai category gốc First Party/Third Party.
- OPP-115 v1.0: 115 policies, 3.792 segments trước loại trùng; 3.760 giữ lại, mười category gốc. Consolidation threshold-0.5-overlap-similarity, union categories gồm singleton annotations.
- Tổng 7.736 đoạn thật. Hai taxonomy chạy riêng; không đổi category thành nhãn an toàn/nguy hiểm. MAPP German, PrivacySpy và case PIA không dùng làm dữ liệu train/test native.
- ZIP chính thức khóa SHA256/CRC; điều khoản research/teaching/scholarship, attribution/noncommercial theo readme. Raw/full-text/model artifacts giữ local; repo không cấp lại quyền phân phối nguồn.

## Môi trường và tái lập native benchmark

Chạy từ root, Windows/Python 3.13.2:

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.lock.txt
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe scripts/dt102.py download-policies --output data/raw/external/2026-12-14
.venv/Scripts/python.exe scripts/dt102.py prepare-policies --mapp data/raw/external/2026-12-14/MAPP_Corpus.zip --opp data/raw/external/2026-12-14/OPP-115_v1_0.zip --output data/processed/policies-NEW
.venv/Scripts/python.exe scripts/dt102.py run-policies --prepared data/processed/policies-NEW --config configs/policy_experiments.yaml --output results/native-NEW
.venv/Scripts/python.exe scripts/dt102.py report-policies --experiment results/native-NEW
```

Đường dẫn output phải mới; không ghi đè run/record/model/threshold đã khóa. Test tích hợp chỉ dùng archive/snapshot thật nếu có local, thiếu thì skip; unit stubs không là dữ liệu thực nghiệm. Modules scenario legacy còn để hồi quy lịch sử nhưng không có lệnh train/run/smoke trong CLI hiện tại và không thuộc workflow nghiên cứu này.

## Thiết kế và kết quả đã có

Five outer source-group folds; mỗi outer-train chia 3 phần fit/tuning, 1 calibration, 1 threshold-validation trong five inner folds. C grid [0.1,1,10] chọn bằng group CV ba folds trong fit; vocabulary học riêng ở từng tuning-training fold. Platt fit trên calibration, raw/Platt có r* riêng chọn trên threshold-validation với FN:FP=5:1, khóa trước outer-test. Không đổi ngưỡng theo test.

Đã có 90 bundles v1 (prior/segment/context) và 30 bundles segment_wide, tổng 120 bundles, seeds 42/43/44. Context có hai nhánh tối đa 12.000 đặc trưng/nhánh; segment_wide tối đa 24.000 để đối chứng maximum budget. Follow-up được thiết kế sau khi xem v1 nên là exploratory; không sửa kết quả hoặc tuyên bố confirmatory.

Báo F1 native macro/micro, class precision/recall, average precision, Brier/log loss/ECE, frozen-threshold cost sensitivity, paired group-bootstrap CI, lỗi và tài nguyên. Cùng splits/config so sánh công bằng; đây không phải demographic fairness. Context không thắng nhất quán. Split khác paper benchmark; không so trực tiếp leaderboard hoặc tỷ lệ survey WFH.

```powershell
.venv/Scripts/python.exe scripts/dt102.py run-policies --prepared data/processed/policies-v1 --config configs/policy_capacity_followup.yaml --output results/capacity-NEW
.venv/Scripts/python.exe scripts/dt102.py audit-policy-followup --reference results/real-policies-20261214-v1 --followup results/real-policies-capacity-20261214-v1 --output results/capacity-audit-NEW.json
```

Kết quả: [native results](docs/native_policy_results.md), [capacity follow-up](docs/capacity_followup_protocol.md), [summaries v1](reports/real-policies-v1/README.md), [frozen follow-up audit](docs/implementation/followup-20261214/followup-audit.json). Raw predictions, model bundles, splits và logs local ở `results/real-policies-20261214-v1/` và `results/real-policies-capacity-20261214-v1/`. Không cần huấn luyện lại chỉ để đổi phạm vi tài liệu; các run lịch sử được giữ nguyên.

## PIA: case study có bằng chứng

[Đọc sáu case](reports/pia-case-study-v1/README.md): hai video meeting, hai BYOD, hai cloud storage. Bốn tài liệu thật được tải (Intune, OneDrive, Zoom, Dropbox); ba nguồn dùng trực tiếp trong sáu chuỗi case. Hai agency PIA URLs không tải được được ghi lỗi và loại khỏi case, không tái dựng.

Mỗi case tách tuyên bố trong nguồn, analytical flow/trust boundary/điều kiện, threat hypotheses, controls tham chiếu, hướng dẫn ứng viên và thông tin chưa biết. OSCAL là knowledge reference, không phải nhãn train/test. Chỉ kiểm tra snapshot byte/hash, re-extraction, locator và control ID/title. Không coi chúng là độ đúng mapping chuyên gia, control effectiveness, residual risk hoặc usability.

```powershell
.venv/Scripts/python.exe scripts/dt102.py prepare-oscal
.venv/Scripts/python.exe scripts/dt102.py verify-pia --collection data/processed/pia-20261214-v2 --raw-directory data/raw/external/pia-20261214-v2
.venv/Scripts/python.exe scripts/dt102.py build-pia-case-study --collection data/processed/pia-20261214-v2 --raw-directory data/raw/external/pia-20261214-v2 --output reports/pia-case-study-NEW
```

Muốn thu thập snapshot mới, dùng `collect-pia --registry configs/pia_sources.json --raw-output data/raw/external/pia-NEW --output data/processed/pia-NEW`. Lệnh trả code 2 khi thiếu nguồn và giữ manifest/snapshot thành công; không giả định website hôm nay có byte giống snapshot trước.

## Tài liệu hiện hành

- [Bộ hình/sơ đồ/bảng hoàn chỉnh](reports/research-pack-v1/README.md): 27 biểu đồ, 8 sơ đồ và 20 bảng từ frozen artifacts thật; [hướng dẫn đưa vào báo cáo](docs/figures_and_tables.md).

- [Phạm vi/RQ/đóng góp](docs/research_scope.md), [protocol native](docs/native_policy_protocol.md), [data card](docs/data_card.md).
- [PIA case protocol](docs/pia_evidence_protocol.md), [giới hạn](docs/limitations.md), [tiến độ](docs/research_completion.md).
- [Phiếu paper WFH](docs/paper_replication.md), [ánh xạ paper](docs/paper_result_mapping.md), [literature/gaps](docs/literature_gaps.md).
- [Bố cục báo cáo cuối kỳ](docs/report_outline.md). Quy trình gán nhãn cũ chỉ ở `docs/archive/annotation-workflow/` để truy vết lịch sử.

Repo: https://github.com/pth-aimy04/Privacy_Assessment_OSCAL. Chỉ làm việc trên tài liệu công khai và artifact local; không quét/tấn công hoặc thao tác tài khoản/thiết bị của người khác.
