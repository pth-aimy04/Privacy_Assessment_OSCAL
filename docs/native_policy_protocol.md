> Phạm vi hiện hành: [native labels + evidence case study](research_scope.md). Không tạo nhãn PIA mới.

# Protocol thực nghiệm thật: MAPP EN và OPP-115

## Nhiệm vụ và nhãn

Đây là **native data-practice classification**, không phải dự đoán nguy cơ/sự cố, không phải bộ phản hồi 214 người của paper WFH. MAPP v1.0 có hai nhóm First Party collection/use và Third Party collection/use. Manual xác nhận mỗi đoạn được ba annotator xem và có thể có zero practices; category `[]` là âm tính trong taxonomy này, không chứng minh không có privacy risk.

OPP-115 v1.0 dùng 10 nhãn gốc, bao gồm Other. Chọn trước bản `consolidation/threshold-0.5-overlap-similarity/`; label của một segment là hợp các category của practice rows thuộc segment đó. Bản consolidation vẫn có singleton annotations, không gọi là majority vote. Không đổi Other thành 3 lớp con của một benchmark khác, nên không đối chiếu trực tiếp leaderboard 12-class PrivacyGLUE.

Không dùng thêm nhãn tự tạo, nhãn control/risk heuristic, bản dịch/paraphrase hoặc synthetic scenario. Fixtures chỉ nằm trong unit tests. Annotation provenance là corpus xuất bản và file/segment locator; không bịa ID người chấm mới.

## Nhập và chất lượng

- Hai ZIP từ nguồn Usable Privacy chính thức, pin SHA256; kiểm tra CRC và giữ readme/terms trong archive. Raw/processed full text không được push Git.
- MAPP: dòng không rỗng là segment, ID bắt đầu 1, match toàn bộ CSV EN trước nhập; German không dùng trong run chính. 64 policy, 3.976 segment.
- OPP: giữ thứ tự tách `|||`, ID bắt đầu 0; bỏ markup bằng HTMLParser, không loại phần tử rỗng trước khi liên kết ID; 115 policy, 3.792 segment không rỗng trước loại lặp.
- Full document groups nối theo source host, canonical URL, exact fulltext hoặc cosine char-5-gram >=0.95. TF-IDF cho grouping chỉ để audit unsupervised trước split, không làm feature model. Corporate parent ownership chưa kiểm tra, chỉ claim source-host/document grouping.
- Không để câu boilerplate ngắn nối mọi policy thành một nhóm. Target segment trùng chính xác giữa các nhóm bị loại khỏi cả hai phía, không chọn nhãn “đúng hơn”. 11 chuỗi/32 record bị loại; giữ 3.976 MAPP + 3.760 OPP = 7.736 record thật.
- 179 documents tạo 174 groups toàn bộ; chạy riêng từng corpus: 64 MAPP groups và 112 OPP groups. Không gộp taxonomy hoặc coi ngôn ngữ/tệp biểu diễn là dataset độc lập.
- Semantic near-duplicate ngoài ngưỡng/document audit vẫn có thể tồn tại; không khẳng định noise/leakage bằng zero tuyệt đối.

## Split và fitting đã khóa trước test

`configs/policy_experiments.yaml`: five outer StratifiedGroupKFold, seed split 42; stratification dùng Third Party theo taxonomy riêng. Mỗi outer-train lại chia 5 group folds: 3 cho fit/tuning, 1 calibration, 1 threshold-validation. C được chọn trên group CV 3 folds **bên trong fit**, mỗi tuning fold tự fit vocabulary riêng. Không có test document/host/group/duplicate target trong development.

Original MAPP TRAIN/TEST giữ trong metadata để truy vết nhưng run dùng nested CV mới, không tự nhận exact benchmark reproduction. Không chọn split bằng kết quả test.

Prior, segment TF-IDF + independent L2 logistic heads, và segment + original previous/next segment TF-IDF. Head model dùng BCE/logistic loss với L2 điều khiển bởi C. Grid [0.1,1,10], chọn mean inner log loss. Seeds 42/43/44, không lấy seed tốt nhất. Max features 12.000 mỗi text branch; context có hai branches nên capacity/compute cao hơn. Kết quả context không tách hoàn toàn lợi ích ngữ cảnh khỏi capacity; Đã chạy segment_wide trần 24.000 ở follow-up exploratory để kiểm soát maximum budget; chưa cô lập mọi khác biệt capacity và chưa chạy encoder. Xem [follow-up](capacity_followup_protocol.md).

Platt chỉ fit trên calibration. FN:FP=5:1 là giả định chọn trước, chưa phải chi phí thực tế đo ở tổ chức. Raw và Platt có r* riêng, chọn trên threshold-validation, tie-break cost nhỏ nhất → recall cao nhất → threshold nhỏ nhất. Model/calibrator/threshold bundle khóa trước outer test, không overwrite. Nếu thiếu hai lớp ở calibration/threshold thì status thiếu hỗ trợ, không tạo xác suất calibrated/ngưỡng giả.

## Kết quả và cách diễn giải

- `fold_metrics.csv`: từng label/fold/variant/seed/mode, positive-class F1, binary macro-F1, micro-F1, precision/recall, average-precision PR-AUC, Brier/log loss, ECE 10 equal-width bins, decision cost, alert fraction và 0.5 cost.
- `report/oof_by_label.csv`: một prediction ngoài mẫu mỗi segment/seed/model, pooled 5 outer folds; coverage của nhãn thiếu calibration được báo rõ.
- `oof_native_aggregate.csv`: native multilabel macro positive-class F1 và micro-F1 chỉ trên labels có OOF coverage đầy đủ, báo số labels so với taxonomy gốc; không gọi là score toàn nhãn nếu thiếu Do Not Track hoặc lớp hiếm.
- Primary label: Third Party ở MAPP và Third Party Sharing/Collection ở OPP. Paired group bootstrap 500 resamples, frozen predictions, matched records; CI unadjusted/exploratory, conditional positive reference support. Không có confirmatory p-value hoặc claim vượt paper.
- Seed std chỉ là thay đổi training, không đại diện population uncertainty. Group bootstrap trên predicted held-out observations không refit model và không đo đầy đủ training uncertainty.
- `run_resources.csv`: một dòng mỗi bundle; training time và RSS sau fit, không phải peak RAM. Không cộng lặp runtime theo label/mode trong fold_metrics.
- PIA hiện là [case study mô tả có bằng chứng](../reports/pia-case-study-v1/README.md), không tạo nhãn mới hoặc risk classifier. Expert mapping/control effectiveness, guidance usability, residual risk và demographic fairness không được đánh giá; encoder/validated cross-corpus transfer là mở rộng tùy chọn. Không suy các kết quả đó từ F1 policy classification.

## Reproducibility và source scope

Run ID `results/real-policies-20261214-v1`, 2 corpora ×5 folds ×3 variants ×3 seeds =90 bundles. Nguồn/record/split/config hashes, lock hashes, code snapshot và environment nằm trong run. Source code snapshot giữ implementation lúc ma trận được khởi chạy; download helper được thêm sau, không đổi fitting code của run. Report có source hash riêng.

Các tài liệu corpus yêu cầu trích dẫn và nêu hướng dẫn gửi publication khi có công bố. Chưa có gửi email nào từ trợ lý và không giả định người dùng đã gửi. Không relicense annotation hoặc underlying policies khi đẩy mã.
