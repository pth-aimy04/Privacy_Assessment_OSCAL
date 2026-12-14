# Kế hoạch chuyển DT102 sang nghiên cứu mô hình privacy

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Không tự động triển khai hoặc gọi sub-agent chỉ vì có kế hoạch này.

**Goal:** Loại bỏ hoàn toàn Streamlit và các thành phần demo dư thừa; chuyển dự án thành bộ thực nghiệm tái lập cho nghiên cứu đánh giá privacy của video meeting, BYOD và cloud storage.

**Architecture:** Pipeline chạy theo lô: nguồn công khai → dữ liệu có provenance và nhãn được rà soát → chia nhóm chống leakage → baseline/mô hình văn bản + ngữ cảnh → hiệu chuẩn → khóa ngưỡng → đánh giá và xuất hình/bảng. OSCAL là nguồn controls; dữ liệu giả lập cũ chỉ phục vụ kiểm thử và baseline quy tắc, không làm ground truth độc lập.

**Tech Stack:** Python; pandas, numpy, scipy, scikit-learn, matplotlib, pytest; JSON/CSV/YAML. Bản đầu dùng TF-IDF và mô hình tuyến tính để kiểm chứng pipeline; encoder cố định và đầu học đa nhiệm là giai đoạn mở rộng sau pilot. Chọn và khóa phiên bản thực tế sau khi xác minh môi trường, không tự ghi các phiên bản chưa kiểm tra.

**Spec:** Các yêu cầu DT102 và yêu cầu bổ sung của người dùng trong chat ngày 08/12/2026; quyết định cho phép Python/notebook nghiên cứu, không làm ứng dụng. Kế hoạch này ghi lại phạm vi và thiết kế để thực thi sau; lượt hiện tại chỉ tạo kế hoạch.

## Ràng buộc chung

- Không có giao diện, server, dashboard, Streamlit hoặc mã gọi dịch vụ thật.
- Đích chính: nhãn `priority_review` theo rubric; không tuyên bố dự đoán xác suất tổn hại thực tế.
- Bài DOI 10.1093/cybsec/tyaf010 là nền tảng vấn đề/khảo sát, không có classifier để chạy lại; baseline ML từ bài bổ trợ phải cùng nhiệm vụ mới được so điểm.
- Nhãn chưa biết không được chuyển thành âm tính; controls ứng viên không phải ground truth đã xác nhận.
- Dữ liệu cùng tài liệu/nhà cung cấp/nhóm tình huống, bản dịch và paraphrase không được lọt qua ranh giới chia tập đã chọn.
- Chọn mô hình, fit calibrator và chọn ngưỡng không được dùng nhãn test. Mỗi model/seed có ngưỡng riêng theo cùng quy tắc, khóa trước test.
- Seeds mặc định 42, 43, 44; không chọn seed tốt nhất để báo cáo.
- Không tạo kết quả nghiên cứu từ dữ liệu/nhãn chưa thu thập; fixture và smoke run phải ghi rõ là kiểm thử.
- Không xóa dữ liệu nguồn, giấy phép hoặc kết quả cũ trước khi có bản sao và manifest đã xác minh.
- Root hiện không có Git; không giả định có thể khôi phục bằng git. Không tự commit hoặc thay đổi remote của repo dữ liệu NIST.

## Hiện trạng đã kiểm tra

| Thành phần | Phát hiện | Hệ quả |
|---|---|---|
| `main.py` | Dashboard Streamlit trộn quy tắc, đánh giá, xuất dữ liệu, giải nghĩa và UI | Tách phần có giá trị trước khi xóa toàn bộ file |
| `src/pipeline.py` | Trùng phần quy tắc/sinh dữ liệu với `main.py` | Chỉ giữ một bản baseline có kiểm thử |
| `detect()` | VM02 ở main yêu cầu `recording_shared`; pipeline không yêu cầu | Hợp nhất theo định nghĩa tình huống, thêm test không ghi hình/không thông báo |
| `tests/test_project.py` | Import `extract_controls`, `assess` không còn được định nghĩa trong main | Test đã lệch phiên bản, thay bằng test theo module mới |
| `README.md` | Nói chỉ dùng stdlib trong khi requirements có Streamlit/pandas | Viết lại theo pipeline nghiên cứu |
| `data/scenarios.json` | 6 đe dọa; RULES trong mã có 7 | Không giữ hai nguồn taxonomy không đồng bộ |
| `results/` | 32 file; có `run_42..44`, `seed_42..44`, bảng tổng hợp khác số findings | Lưu nguồn gốc từng nhóm, không chọn một nhóm làm kết quả cuối tùy ý |
| Chỉ số cũ | P@3/R@3 dựa trên mapping do cùng dự án đề xuất; ba seed thay đổi mẫu giả lập | Chỉ là diagnostic nội bộ, không chứng minh tổng quát hóa |
| OSCAL | Git commit `78650f02ad9321bb7b817846f8fbd4f2bcd620de`; catalog version 5.2.0 | Giữ snapshot khóa phiên bản |

SHA256 catalog đã tính trực tiếp, khớp `results/manifest.json`:
`01f37cf90ea99d92242c936cbfbdebcc338eef1f71454e2acac36cc56e9bc062`.

Repo con `data/oscal-content` không báo thay đổi qua `git status --short`. Không phát hiện AGENTS.md trong cây dự án và các cấp cha đã kiểm tra. Chưa chạy suite hiện tại trong lượt lập kế hoạch; các nhận định về test là từ đọc mã.

## Trọng tâm rà soát

1. Mẫu thiếu trường hoặc giá trị unknown: không mặc định an toàn (Task 3).
2. Catalog thay checksum, nhóm lồng nhau hoặc thiếu control: thất bại rõ ràng, không âm thầm tính coverage 100% (Task 2).
3. Paraphrase/bản dịch/tài liệu cùng nguồn vượt split: chặn trước huấn luyện (Task 3).
4. Test chỉ có một lớp, không có positive hoặc lớp hiếm không đủ mẫu: báo metric không xác định và hạn chế, không thay bằng số đẹp (Task 5).
5. Chạy lại ghi đè model/ngưỡng/kết quả: từ chối hoặc tạo run ID mới, giữ manifest (Task 4–5).

## Cấu trúc đích

```text
README.md
pyproject.toml
requirements.txt                  # dependency runtime trực tiếp, khóa phiên bản
requirements.lock.txt             # toàn bộ môi trường đã xác minh
.gitignore
configs/{data,baseline,model,evaluation}.yaml
data/
  raw/                            # nguồn nguyên trạng được phép lưu
  annotations/                    # nhãn độc lập, bản phân xử, codebook version
  processed/                      # dữ liệu dẫn xuất
  splits/                         # ID và manifest chia tập cố định
  knowledge/                      # OSCAL snapshot tối thiểu, LICENSE, provenance
src/dt102/
  catalog.py                      # đọc, kiểm tra nguồn OSCAL
  dataset.py                      # schema, chất lượng, gán nhóm, chia tập
  baselines.py                    # majority, quy tắc, TF-IDF
  models.py                       # văn bản + ngữ cảnh; mở rộng khi đủ dữ liệu
  calibration.py                  # fit/load calibrator và ngưỡng đã khóa
  evaluation.py                   # chỉ số, CI, so sánh theo nhóm
  traceability.py                 # evidence–threat–control, kiểm tra điều kiện
  reporting.py                    # bảng và hình tĩnh
scripts/                          # CLI mỏng gọi src, không sao chép logic
tests/fixtures/                   # dữ liệu nhỏ, tuyệt đối không dùng làm test nghiên cứu
tests/test_*.py
results/<experiment_id>/           # config, manifests, logs, model, predictions, metrics
reports/{figures,tables}/
docs/                             # paper, gaps, data card, protocol, giới hạn
```

Không tạo module, notebook hoặc thư mục rỗng chỉ để đầy cây. Mỗi thành phần được thêm ở task thực sự sử dụng nó.

## Task 1: Sao lưu, hợp nhất baseline và loại bỏ giao diện

**Files:** xóa `main.py` sau tách logic; thay `src/pipeline.py`, `tests/test_project.py`, `tests/test_pipeline.py`; sửa `requirements.txt`, `README.md`; thêm `src/dt102/baselines.py`, `tests/test_baselines.py`, `.gitignore`.

**Interfaces:** `detect_rules(record: dict) -> list[str]`; cùng một nguồn định nghĩa rules, không phụ thuộc UI. Quy tắc chỉ nhận đầu vào quan sát được; không dùng nhãn chuyên gia làm feature.

- [ ] Tạo inventory đường dẫn, kích thước và SHA256; sao lưu mã tự viết và toàn bộ `results/` ra thư mục anh em ngoài project, tên có timestamp. Xác minh hash bản sao trước khi xóa; không overwrite backup.
- [ ] Viết test VM02: không ghi hình + không thông báo → không VM02; có ghi hình + không thông báo → VM02; có thông báo → không VM02. Viết test giữ hành vi âm/dương của 6 quy tắc còn lại và replay seed.
- [ ] Chạy test mới để thấy thiếu API mới; chuyển quy tắc và logic cần giữ vào module; sửa sai khác VM02 theo định nghĩa, không giữ hai bản detect/risk.
- [ ] Chuyển nội dung PIA_META, hướng dẫn và mapping hữu ích thành dữ liệu ứng viên có trạng thái `unreviewed`; không xem chúng là annotation độc lập. Chuyển bộ sinh giả lập vào fixture/test support khi cần.
- [ ] Xóa toàn bộ `main.py`, UI, CSS, graphviz phục vụ UI, imports và dependency Streamlit sau khi không còn consumer. Bỏ import main trong test.
- [ ] Đưa kết quả cũ về bản sao ngoài workspace với README ghi rõ chỉ là kiểm thử/quy tắc; xóa khỏi `results/` đang hoạt động. Không gọi hai cây `run_*`/`seed_*` là trùng byte nếu chưa so hash.
- [ ] Xóa `__pycache__`, `.pyc` và cache phát sinh trong project; bỏ qua repo upstream cho đến Task 2. Mọi recursive delete phải resolve và kiểm tra nằm trong workspace; dùng `Remove-Item -LiteralPath`, không phối hợp shell.
- [ ] Kiểm tra: `python -m pytest tests/test_baselines.py -q`; tìm imports/dependencies/commands Streamlit trong mã, config, README và requirements. Chỉ cho phép tên Streamlit trong tài liệu lịch sử/kế hoạch này; không còn mã thực thi dùng Streamlit.

**Hoàn thành khi:** baseline có một nguồn, không giao diện, không phụ thuộc Streamlit, dữ liệu cũ có bản sao xác minh.

## Task 2: Khóa nguồn OSCAL và thu gọn dữ liệu upstream

**Files:** thêm `src/dt102/catalog.py`, `scripts/prepare_oscal.py`, `data/knowledge/oscal/manifest.json`, LICENSE và catalog JSON; thêm `tests/test_catalog.py`; bỏ bản clone đầy đủ khỏi workspace sau kiểm tra.

**Interfaces:** `load_controls(path: Path, expected_sha256: str) -> dict[str, dict]`; `prepare_oscal(commit: str, output: Path) -> dict` tạo manifest gồm source URL, commit, version, schema version, download timestamp và SHA256.

- [ ] Viết test catalog lồng nhóm/controls, thiếu file, sai checksum, ID không tồn tại, và canonical ID thống nhất; chạy thấy API chưa tồn tại.
- [ ] Giữ một bản JSON catalog Rev.5, giấy phép và manifest. Xác minh parser trả về cùng tập ID như snapshot hiện tại; không giữ JSON-min/XML/YAML như mẫu độc lập.
- [ ] Viết script lấy đúng commit rồi xác minh hash; hỗ trợ dùng cache có sẵn, không tải mới nếu cache hợp lệ. Kiểm thử việc chuẩn bị snapshot từ fixture/local cache; kiểm tra tải mạng riêng khi thực thi.
- [ ] Bảo toàn clone hiện tại ở vị trí lưu nguồn ngoài workspace trước khi thu gọn; không sửa nội dung upstream. Sau kiểm tra round-trip, loại `data/oscal-content` khỏi cây nghiên cứu đang hoạt động.
- [ ] Cập nhật loader và tài liệu; `python -m pytest tests/test_catalog.py -q` phải đạt, trường hợp thiếu nguồn phải hướng dẫn chuẩn bị và trả exit code khác 0.

**Hoàn thành khi:** snapshot tái lập được từ manifest; không còn cả repo upstream và nhiều định dạng không dùng trong project.

## Task 3: Dữ liệu có nguồn gốc, codebook và chống leakage

**Files:** `docs/{paper_replication,literature_gaps,data_sources,data_card,annotation_protocol}.md`; `configs/data.yaml`; `src/dt102/dataset.py`; `scripts/prepare_data.py`; `tests/test_dataset.py`.

**Interfaces:** `validate_records(records: list[dict]) -> list[dict]` trả lỗi có ID; `assign_groups(records: list[dict]) -> list[dict]`; `build_splits(records: list[dict], config: dict) -> dict[str, list[str]]`.

- [ ] Lập bảng nguồn, phiên bản/ngày thu thập, điều khoản, raw access, nhãn, cập nhật và vai trò; phân biệt đã xác minh với chưa lấy được. Lập matrix paper–gap–RQ–thí nghiệm; không tuyên bố tổng hợp hết lĩnh vực.
- [ ] Định nghĩa schema: `id`, `source_id`, `document_id`, `provider_id`, `scenario_family_id`, `language`, `domain`, `text`, `context`, `synthetic`, `priority_review`, `threat_labels`, `evidence`, `annotation_status`. Unknown là null, không phải false.
- [ ] Chốt rubric ưu tiên và codebook đe dọa; gán nhãn pilot 60–100 tình huống bằng hai người, đo đồng thuận trước phân xử. Đây là việc con người phải làm; code không thay thế bằng detect_rules hoặc tự tạo nhãn để đủ số lượng.
- [ ] Viết test thiếu trường/nhãn, null, conflicting labels, exact duplicate, paraphrase và bản dịch chung family; đảm bảo không có group overlap giữa train/valid/calibration/threshold/test.
- [ ] Chuẩn hóa nội dung, phát hiện trùng chính xác/gần trùng và rà soát cặp nghi ngờ; không loại phủ định hoặc điều kiện. Nối các quan hệ nhóm thành nhóm chia tập bảo thủ; nếu quá ít nhóm thì báo không đủ điều kiện.
- [ ] Chia theo nhóm và cân đối gần đúng miền/nhãn; fit mọi vocabulary/imputer/scaler/weights chỉ trên train. Khóa split IDs và hash; valid/test không oversample.
- [ ] Sau pilot, quyết định quy mô và lựa chọn holdout hoặc nested/group cross-validation theo số nhóm thực tế. Không cam kết tỷ lệ chia cố định khi chưa biết lượng dữ liệu.
- [ ] `python -m pytest tests/test_dataset.py -q`; CLI kiểm tra dữ liệu chưa gán nhãn phải báo chưa đủ điều kiện chạy nghiên cứu; xuất bảng chất lượng và histogram miền/nhãn.

**Hoàn thành khi:** dữ liệu tham chiếu có annotation thật và split hợp lệ; fixture chỉ chứng minh pipeline hoạt động. Không tính task hoàn thành chỉ vì có schema.

## Task 4: Baseline và mô hình đề xuất

**Files:** `src/dt102/{baselines,models}.py`; `scripts/train.py`; `configs/{baseline,model}.yaml`; `tests/test_training.py`; cập nhật môi trường khóa.

**Interfaces:** `train_model(train_records: list[dict], valid_records: list[dict], config: dict, output: Path) -> dict`; ghi model, config, input hash, seed, feature schema và log. Hàm không nhận test.

- [ ] Viết test pipeline không fit vocabulary trên valid, không nhận target/control reference làm feature, và cùng seed tái lập được baseline.
- [ ] Chạy majority, quy tắc cố định, TF-IDF + logistic regression, TF-IDF + context one-hot/numeric + logistic regression. Các model dùng cùng split và ngân sách tuning ghi trước; không tuyên bố đây là kiến trúc novel.
- [ ] Đánh giá feasibility sau pilot. Nếu đủ nhãn/tài nguyên, thêm encoder cố định + đầu ưu tiên/đe dọa; loss BCE_priority + lambda * BCE_threat + gamma * regularization. Chọn lambda/gamma trên valid; không bắt buộc transformer nếu dữ liệu không đủ.
- [ ] Nếu dùng encoder pretrained, ghi tên/revision/checksum và rủi ro contamination benchmark. Nhãn nguy cơ và đánh giá chủ quan không được làm input trá hình.
- [ ] Tái lập baseline từ PrivacyGLUE trên nhiệm vụ/corpus tương ứng ở tuyến phụ; không gộp nhãn OPP-115/PolicyIE với `priority_review` nếu chưa có annotation mới.
- [ ] `python -m pytest tests/test_training.py -q`; smoke run bằng fixture lưu vào thư mục smoke riêng, ghi rõ không phải kết quả khoa học.

**Hoàn thành khi:** baseline được huấn luyện bằng dữ liệu hợp lệ, có model artifact và truy vết config; phần kiến trúc mở rộng chỉ thực hiện sau quyết định dựa trên pilot.

## Task 5: Hiệu chuẩn, ngưỡng khóa và ma trận đánh giá

**Files:** `src/dt102/{calibration,evaluation}.py`; `scripts/{calibrate,evaluate,run_experiments}.py`; `configs/evaluation.yaml`; `tests/{test_calibration,test_evaluation}.py`.

**Interfaces:** `fit_calibrator(y_true, scores, method: str) -> object`; `select_threshold(y_true, probabilities, costs: dict) -> dict`; `evaluate_locked(model_bundle: Path, test_records: list[dict], output: Path) -> dict`. Bundle chứa calibrator, threshold, hashes và provenance tập fit/chọn ngưỡng.

- [ ] Viết test đổi nhãn test không làm đổi ngưỡng đã lưu; evaluator không gọi fit/select_threshold; chặn dùng test ID để calibrate. Tie-break ngưỡng chọn theo chi phí nhỏ nhất, recall cao nhất, rồi ngưỡng nhỏ nhất.
- [ ] Chọn chi phí FN/FP trên development trước, ghi rõ giả định; fit calibrator trên calibration, chọn ngưỡng trên threshold-validation riêng, hoặc dùng quy trình out-of-fold đã định trước khi thiếu dữ liệu.
- [ ] Lưu ngưỡng riêng theo model/seed; evaluator chỉ đọc bundle và không ghi đè. Chạy test ngoài miền giữ nguyên model/calibrator/ngưỡng từ miền nguồn.
- [ ] Viết test lớp đơn/không positive: metric không xác định trả null kèm lý do; trọng số mất cân bằng không được fit trên test. Test run ID đã tồn tại không được overwrite.
- [ ] Chạy seeds 42/43/44, giữ toàn bộ kết quả; cùng protocol cho các model. Ma trận chính: holdout theo nhóm và leave-one-domain-out khi có đủ mẫu. Benchmark OPP-115/PolicyIE là tuyến riêng.
- [ ] Tính macro/micro-F1, precision/recall, PR-AUC, Brier, log loss, ECE kèm cách chia bin, decision cost, theo miền, runtime/RAM. Bootstrap CI và paired comparison theo group, không coi ba seed là ba dataset độc lập.
- [ ] Ablation: bỏ ngữ cảnh, bỏ quyền tự chủ, bỏ đầu threat nếu có, bỏ calibration, ngưỡng 0.5 vs ngưỡng valid. Phân biệt cải thiện dự đoán với cải thiện calibration.
- [ ] `python -m pytest tests/test_calibration.py tests/test_evaluation.py -q`; thử run đánh giá chỉ đọc bundle đã khóa trên fixture trước khi chạy dữ liệu nghiên cứu.

**Hoàn thành khi:** mọi kết quả gắn model/split/ngưỡng và không có tuning trên test; báo cả kết quả bất lợi.

## Task 6: Truy vết, hình/bảng, báo cáo và tái lập từ đầu

**Files:** `src/dt102/{traceability,reporting}.py`; `scripts/build_report.py`; `tests/test_traceability.py`; `README.md`; `docs/{evaluation_protocol,limitations,paper_result_mapping}.md`; `reports/`.

**Interfaces:** `build_traceability(record: dict, prediction: dict, controls: dict) -> dict`; xuất evidence, threats, control candidates, review status, assumptions và residual-risk evidence. Thiếu bằng chứng triển khai thì residual risk là null.

- [ ] Viết test control không tồn tại bị báo lỗi; mapping unreviewed không được tính là validated; thiếu evidence không được sinh residual-risk improvement.
- [ ] Rà soát mapping độc lập với người phát triển model; đánh giá threat/control coverage trên bộ tham chiếu và traceability riêng với metric phân loại.
- [ ] Xuất hình tĩnh: phân bố, đồng xuất hiện nhãn, PR curve, reliability diagram, confusion/error slices, CI theo miền, ablation và chi phí. Không tạo UI hay dashboard.
- [ ] Tổ chức usability bằng hồ sơ/bảng đánh giá với tác vụ, thời gian và lỗi hiểu; nếu chưa thu thập thì ghi chưa đánh giá, không tự suy từ traceability.
- [ ] Viết README chạy từ môi trường mới: chuẩn bị nguồn → kiểm tra nhãn → chia tập → train → calibrate/threshold → evaluate → hình/bảng; ghi prerequisites và trường hợp dữ liệu không được phân phối lại.
- [ ] Khóa dependencies sau cài và test thực tế, kiểm tra `python -m pip check`; chạy `python -m pytest -q` và smoke pipeline. Chạy nghiên cứu đầy đủ chỉ khi đủ nhãn thật.
- [ ] Đối chiếu 20–30 trang báo cáo với đóng góp: bộ dữ liệu, ngữ cảnh, hiệu chuẩn/ngưỡng, công bằng, ablation/ổn định, giới hạn; không dùng kết quả giả lập cũ như evidence mới.

**Hoàn thành khi:** tái lập được từ hướng dẫn; không secret/PII; kết quả thực và minh họa được phân biệt rõ.

## Danh sách xử lý file cũ

| File/thư mục | Quyết định |
|---|---|
| `main.py` | Xóa hoàn toàn sau khi trích xuất quy tắc và metadata có ích |
| `src/pipeline.py` | Thay bằng package nghiên cứu; không giữ bản logic thứ hai |
| `tests/test_project.py` | Xóa test import main; thay test catalog và baseline |
| `tests/test_pipeline.py` | Chuyển ca hữu ích, sửa theo API chuẩn rồi bỏ file cũ |
| `data/scenarios.json` | Chuyển thành seed examples/codebook có provenance và trạng thái unreviewed; bỏ bản cũ sau chuyển |
| `results/*` hiện tại | Bản sao xác minh ngoài workspace, loại khỏi tập kết quả nghiên cứu đang hoạt động |
| `data/oscal-content/` | Giữ snapshot JSON + LICENSE + manifest, lưu clone ngoài workspace rồi loại bản clone đầy đủ |
| `__pycache__/`, `*.pyc` | Xóa; thêm ignore |
| `README.md`, `requirements.txt` | Viết lại, bỏ Streamlit; pandas chỉ giữ nếu pipeline mới dùng |
| Tài liệu kế hoạch | Giữ làm lịch sử quyết định; nhắc Streamlit ở đây không phải dependency còn sót |

## Thứ tự triển khai và điểm dừng hợp lệ

1. Task 1–2: dọn giao diện và nguồn; baseline quy tắc chạy độc lập.
2. Task 3: chuẩn hóa và pilot gán nhãn; đây là điều kiện bắt buộc trước thực nghiệm khoa học.
3. Task 4–5: chạy baseline trước, thêm biến thể có căn cứ, khóa calibration/ngưỡng và đánh giá.
4. Task 6: truy vết, hình/bảng, usability và báo cáo.

Khi thiếu nhãn/chuyên gia, vẫn có thể hoàn tất việc dọn dự án và kiểm thử pipeline bằng fixture, nhưng phải ghi thực nghiệm nghiên cứu chưa hoàn tất. Không sinh thêm dữ liệu theo cùng quy tắc để che điều kiện thiếu này.

## Tự rà soát kế hoạch

- Bao phủ yêu cầu: bỏ Streamlit, nguồn dữ liệu/cập nhật/giấy phép, khoảng trống, gán nhãn, chống trùng/leakage, baseline, loss, calibration, ngưỡng valid riêng, đóng băng test, fairness, ablation, stability và tái lập.
- Không xóa source/results trước backup kiểm chứng; không gọi dữ liệu tổng hợp là thực địa; không tuyên bố có classifier trong paper gốc.
- Các interface train và threshold không nhận test; evaluator không có nhiệm vụ fit. Task 3–5 sở hữu test cho 5 rủi ro ưu tiên đã nêu.
- Tại thời điểm lập kế hoạch chưa triển khai. Trạng thái thực thi mới nhất ngày 08/12/2026: xem `docs/implementation/progress.md` và `docs/implementation/verification.json`. Task 1–2 đã thực thi; Task 3–6 có hạ tầng/mã/tài liệu nhưng annotation độc lập, thực nghiệm khoa học, expert/usability và báo cáo kết quả vẫn chưa hoàn tất.
