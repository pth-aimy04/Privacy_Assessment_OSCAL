> Cập nhật phạm vi: dùng nhãn native công khai và PIA case study có bằng chứng; không gán nhãn PIA mới. Xem [scope hiện hành](../../research_scope.md). Những kế hoạch gán nhãn/nhân lực bên dưới là lịch sử, không còn là workflow hiện tại.

# Kế hoạch nghiên cứu DT102 chỉ dùng dữ liệu thật

**Ngày:** 14/12/2026. **Trạng thái hiện tại:** đã có importer/native training và Git; 90 bundles v1 + 30 đối chứng segment_wide, cùng collection PIA bốn tài liệu chưa review. Xem [tiến độ cập nhật](../../research_completion.md). Các câu trạng thái “chưa triển khai” bên dưới là kế hoạch lịch sử, không phản ánh tiến độ hiện tại.

**Mục tiêu:** phát triển mô hình nhận diện thực hành xử lý dữ liệu từ văn bản thật, hỗ trợ hồ sơ PIA cho video meeting, BYOD và cloud storage; đánh giá công bằng, hiệu chuẩn và truy vết. Bài WFH gốc là nền tảng vấn đề; không có classifier để chạy lại và raw survey không công khai.

**Quyết định quan trọng:** không tiếp tục huấn luyện `priority_review` từ tình huống tự dựng. Benchmark chính trước mắt phải dùng nhãn gốc công khai. Nhãn “cần ưu tiên rà soát” chỉ thêm khi nhóm gán độc lập trên hồ sơ/đoạn thực có đủ bằng chứng. Không biến một policy practice, một điểm rating, hay một vụ việc dương thành nhãn rủi ro tùy ý.

## 1. Các hướng đã cân nhắc

| Hướng | Điều kiện/đánh đổi | Quyết định đề xuất |
|---|---|---|
| Chỉ benchmark corpus policy thật | Dữ liệu/nhãn sẵn; đáp ứng training/calibration nhưng xa PIA WFH nếu thiếu case study | Dùng làm tuyến kỹ thuật A |
| Chỉ PIA/case public đúng WFH | Sát đề; ít nhóm/tài liệu và nhãn ML mới cần người chấm | Dùng làm tuyến B và đánh giá truy vết, không bịa hàng nghìn mẫu |
| A + B, giữ hai loại kết luận riêng | Cần importer/taxonomy riêng nhưng đủ tính khả thi và đóng góp môn học | **Khuyến nghị thực hiện** |

Không chọn hướng khảo sát lại người lao động làm điều kiện bắt buộc: cần tuyển mẫu và quy trình đạo đức, trong khi đề hiện có thể dùng dữ liệu công khai. Nếu giảng viên yêu cầu kết luận về cảm nhận người dùng, phải bổ sung nghiên cứu người tham gia thật.

## 2. Ba tầng dữ liệu

### A. Benchmark công khai có nhãn thực

- A1: MAPP EN hiện đã có local, 64 policies/3.976 policy-segments có annotation. Chốt native labels và coverage theo manual, không đếm dòng attribute/tệp ZIP là mẫu độc lập.
- A2: OPP-115 ưu tiên lấy tiếp; giữ nhãn đa nhãn gốc và provenance. Không ép category không tương ứng thành cùng lớp.
- A3: PolicyIE/PI-Extract chỉ thêm sau khi có archive/provenance/license và đối chiếu task. Không tải mọi benchmark chỉ để tăng số dataset.
- MAPP DE là tùy chọn đa ngôn ngữ, không gộp với EN mà không có protocol/language-capable encoder; không dịch giả tạo để tạo test độc lập.
- PrivacySpy là nguồn phụ để tìm bằng chứng/chuyển thời gian và nguồn, không phải gold standard harm/risk.

### B. Corpus đúng miền DT102 từ nguồn thực

- Thu thập policy/support/data sheets và PIA public đã xác minh của Zoom, Microsoft/Intune/OneDrive, Dropbox; mở rộng nguồn sau khi kiểm tra truy cập và quyền.
- Mục tiêu thiết kế ban đầu: 20–30 tài liệu, 10–15 tổ chức/nhà cung cấp nếu thu thập được; 200–400 đơn vị bằng chứng là mục tiêu công việc, **không phải số mẫu đã có**. Không đạt thì thu hẹp claim/case study, không sinh thêm tình huống.
- Một đơn vị là đoạn gốc có locator hoặc một assertion thực trong PIA, giữ surrounding context. Không paraphrase hàng loạt làm augmentation. Lưu source entity, system provider, document, version, collection family riêng.
- Ít nhất hai người gán độc lập trên tập mở rộng. Evidence, data subject, actor/recipient, action, purpose, retention, notice/autonomy, threat và control relevance có unknown. Không fill giá trị cấu hình nếu tài liệu không nói.
- Tách PIA descriptive claims, vendor claims và case allegations/order. Chúng là nguồn tham chiếu khác mức chứng cứ; không tự chứng minh control hoạt động.

### C. Knowledge/control reference

Giữ NIST OSCAL snapshot và LINDDUN versioned knowledge. C là reference cho mapping, không phải train/test samples. Chính sách, guideline, complaint và order không trộn thành cùng population để tính một accuracy chung.

## 3. Nhiệm vụ mô hình và đầu ra có ý nghĩa

**Tuyến A:** dự đoán nhãn thực hành dữ liệu theo annotation gốc. Bắt đầu bằng nhận diện Third Party trên MAPP nếu scheme xác nhận đây là disclosure/third-party practice; First Party có thể là nhãn thứ hai. Xác minh toàn bộ ý nghĩa nhãn và `[]` trước định nghĩa âm tính. Với OPP dùng native multi-label head riêng.

- Input: đoạn gốc, heading/neighbor context có thật; không dùng rubric answers, annotator rationale chứa đáp án, score, target hoặc control labels làm feature.
- Output: p(practice label | source text), đoạn bằng chứng và provenance. Xác suất này không là p(tổn hại).
- Baseline: prior, TF-IDF + logistic regression; encoder cố định hoặc PrivBERT có cùng head nếu tài nguyên cho phép. Mô hình đề xuất kết hợp segment + document context, không tự nhận neural novelty khi chỉ concatenate feature.
- Loss: binary cross-entropy cho nhãn nhị phân; tổng BCE cho multi-label, masked cho nhãn unknown. Trọng số tính trên train; kiểm tra lại calibration khi dùng weights.

**Tuyến B:** evidence → data flow → threat → controls → user guidance. Chỉ có classifier `priority_review` khi có rubric/nhãn độc lập và đủ số nhóm; nếu không, đánh giá cấu trúc, độ đúng/đủ với hồ sơ tham chiếu và agreement của người đánh giá. Residual risk để unknown nếu thiếu bằng chứng thực thi; không học label đó từ điểm heuristic.

## 4. Những thay đổi cần làm trong mã hiện tại

| Thành phần | Thay đổi dự kiến | Kiểm chứng |
|---|---|---|
| `data/raw/external/` | Download có checksum, điều khoản và metadata; raw giữ local | Hash/CRC; Git ignore raw; nguồn tải lại được hoặc ghi quyền hạn |
| `src/dt102/dataset.py` | Tách schema đoạn policy thật khỏi schema scenario cũ; `task`, `dataset_id`, native labels, spans/locator và annotation origin | Không tự sinh priority_review/context; chấp nhận provenance của annotation xuất bản, không bịa annotator IDs |
| Module importer mới | MAPP trước, OPP sau; loại packaging files; map policy/segment không lệch | Đếm 64/91 policies; kiểm tra text join/offset; label distributions; versioned crosswalk |
| `models.py` | Head riêng cho native task; segment-only và surrounding-context | Vocabulary/encoder tuning train-only, rationale/ratings bị loại khỏi input |
| `calibration.py` | Calibrator và threshold riêng mỗi model/label khi đủ nhãn | Không dùng test; khóa manifest; không tạo r* cho class calibration không đủ positive/negative |
| `evaluation.py` | Group CV, native task metrics, unknown masks, class-wise calibration | Không so chéo F1 giữa task khác nhau; null + reason cho metric không xác định |
| `reporting.py` | Bảng dữ liệu thực, source/date/domain slices; synthetic outputs không xuất vào scientific report | Manifest phải ghi real-data provenance; report không tự trỏ smoke fixtures |
| README/docs | Run thật là đường chính; fixture chỉ unit tests | Không có lệnh dùng giả lập làm kết quả chính; raw third-party không push |

Chưa sửa code huấn luyện trong lượt lập kế hoạch này. Không chỉ đổi synthetic flag để làm schema cũ chạy được.

## 5. Chia tập và đánh giá

1. Xây registry thống nhất policy URL, owner, document version và source corpus. Chuẩn hóa text để phát hiện exact/near duplicates; rà soát các cặp ngữ nghĩa nghi ngờ và cùng parent company.
2. Tất cả đoạn cùng policy/version/source lineage phải cùng nhóm. Mô tả hai đánh giá: unseen-document và unseen-provider; không gộp chúng thành một claim. Nếu chỉ có Microsoft làm nhiều case, không gọi đó là nhiều provider độc lập.
3. Với 64 policy MAPP EN, ưu tiên nested group CV trên development và một holdout theo nhóm được khóa trước; số folds chốt theo số nhóm và class support. Không chia cứng thành năm tập nhỏ khi khiến calibration thiếu lớp. Không thử nhiều split rồi chọn đẹp.
4. Trong mỗi outer fold, fit/tune/calibrate/select-threshold chỉ từ outer-train bằng inner split hoặc OOF protocol định trước. Outer-test không tham gia bất kỳ lựa chọn nào. Không dùng outer-test để chọn protocol/label mapping.
5. Mỗi model có r* riêng theo cùng mục tiêu/cost đã chốt, từng nhãn nếu multi-label. Đóng băng khi chạy test. Cost FN/FP là giả định nghiên cứu, báo sensitivity trên grid đã chốt trước.
6. Báo macro/micro-F1, class precision/recall, PR-AUC, Brier/log loss, reliability diagrams, ECE kèm binning, calibration support, alert burden và decision cost. Không gọi practice detection là breach detection.
7. Ba seed cho mỗi model/split. Bootstrap và paired comparison theo policy/provider, không theo đoạn; báo effect size/CI và chỉnh multiple comparisons nếu có nhiều kiểm định. Seed không tạo dataset mới.
8. Ablation: segment-only vs context; bỏ metadata source-independent; calibrated vs uncalibrated; 0.5 vs validation r*; class-weight sensitivity. Chỉ ablate autonomy khi field này thực sự có nhãn/bằng chứng, không giả một cột cho đủ yêu cầu.
9. External test chỉ trên nhãn có định nghĩa tương thích, crosswalk được khóa trước và không trùng tài liệu. Không gộp OPP/MAPP/PolicyIE nếu nhãn khác. Tiếng Đức là thí nghiệm riêng.
10. Tuyến B: threat/control coverage với bộ tham chiếu được rà soát, traceability correctness, thời gian/độ hiểu khi có người tham gia thật. Case chỉ dương không đủ tính specificity/calibration; benchmark thực hành dữ liệu và case audit có bảng riêng.

## 6. Các giai đoạn, đầu ra và điều kiện chuyển bước

| Giai đoạn | Công việc | Đầu ra/điều kiện |
|---|---|---|
| 0 — Audit nguồn | Hoàn thành lượt này: nguồn chính thức, tải MAPP/PrivacySpy, manifest/hash, nhận diện nhãn lệch/cũ | Bảng nguồn và kế hoạch; chưa có model results |
| 1 — Native importer | MAPP + label semantics; hoàn tất OPP download; giữ readme/license | Parsed records join đúng text/segment, EDA và dữ liệu thật; không training nếu thiếu provenance/rights |
| 2 — Protocol khóa | Pilot chất lượng/nhãn, group IDs, chọn task và CV khả thi, chi phí/ngưỡng | Protocol version, split manifest, label crosswalk được chốt trước test |
| 3 — Baseline thật | Fit prior/TF-IDF, calibration và r* theo protocol; 3 seed | Raw predictions, log, metrics, environment và model artifacts thực |
| 4 — Biến thể + đánh giá | Context/encoder nếu có cơ sở; ablation/CI/cost; benchmark paper bổ trợ cùng task | Bảng so sánh công bằng; giữ cả kết quả xấu; không so classifier với tỷ lệ survey |
| 5 — PIA đúng miền | Thu thập case docs thật, hai người rà soát, mapping OSCAL/LINDDUN và guidance | Corpus B + nguồn, agreement, traceability/control results; thiếu nhãn thì để case study |
| 6 — Báo cáo và Git | Báo cáo 20–30 trang, slide; mã/manifest và dữ liệu dẫn xuất được phép | Loại raw có hạn chế, metadata liên hệ/contributor, local paths và secrets; không push ZIP chỉ vì public |

Thời gian phụ thuộc gán nhãn và quyền truy cập; không cam kết ngày hoàn thành khi chưa biết nhân lực. Có thể chạy tuyến A trước, thu thập B song song bằng người trong nhóm. Không yêu cầu ứng dụng/web/Streamlit.

## 7. Tiêu chí dừng và trung thực kết quả

- Thiếu dataset tải đủ/license/provenance → giữ trạng thái pending, không chạy giả lập thay thế.
- Thiếu nhãn priority thật → chỉ báo practice classification và PIA evidence audit; không tuyên bố đã học risk model.
- Thiếu số nhóm/lớp → thu hẹp model/protocol có lý do trước test; không chia paraphrase cùng document thành train/test.
- Không tìm được control thực thi/quan sát tổn hại → residual risk/harm probability chưa đo.
- Source snapshots cũ → đánh giá theo thời điểm của snapshot, không gắn nhãn sang policy 2026. Bản Dropbox effective 2027 chưa áp dụng ngày audit.
- Không có dữ liệu nhân khẩu học phù hợp → domain/source performance slices, không claim demographic fairness.

## 8. Bàn giao cuối dự kiến

Bộ nhãn công khai được giữ nguyên provenance + corpus DT102 thực có evidence/nhãn rà soát; importer và scripts nghiên cứu; model/calibration/threshold; bảng EDA/quality/leakage; kết quả thật ba seed và CI/ablation; hồ sơ data flow–threat–control; báo cáo/slide; manifest nguồn/giấy phép. 120 fixture và 9 ví dụ do trợ lý tạo không nằm trong corpus, train/validation/test hoặc bảng kết quả khoa học.
