# Protocol thực nghiệm

1. Tập nhãn phải sẵn sàng; không dùng output quy tắc làm target. Khóa codebook, source manifest và hash dữ liệu.
2. Group split: train 60%, valid 10%, calibration 10%, threshold-validation 10%, test 10% theo folds nhóm, tỷ lệ chỉ gần đúng theo số mẫu. Grouping bảo thủ theo provider có thể làm thiếu nhóm; khi đó thu thập thêm hoặc duyệt protocol CV khác.
3. Cùng split cho mọi model/seed; 42/43/44 là training seeds, split_seed=42 cố định. Tuning C thuộc [0.1,1,10], chọn valid log loss; không fit lại trên valid.
4. Fit TF-IDF/one-hot và classifier trên train. Chỉ biến ngữ cảnh allowlist được dùng; không đưa evidence/threat/control labels vào input. Dummy dùng prior, không gọi đó là kiến trúc hiệu năng cao.
5. Fit Platt trên calibration. Chọn r* trên threshold-validation bằng FN_cost=5, FP_cost=1. Tỷ lệ này là giả định cần giảng viên/nhóm chốt trước nghiên cứu, không phải chi phí thực tế đã đo.
6. Tie-break: cost nhỏ nhất, recall cao nhất, ngưỡng nhỏ nhất. Candidate threshold gồm xác suất quan sát, 0 và sentinel >1 để biểu diễn không cảnh báo. Ngưỡng chỉ áp dụng đầu ưu tiên nhị phân, không phải toàn bộ LINDDUN.
7. Bundle khóa model, training metadata, calibrator checksum và threshold. Evaluator không fit, không chọn ngưỡng lại, không overwrite. Giữ lock hash trong kết quả. Artifact joblib chỉ nạp từ pipeline do nhóm tạo/tin cậy.
8. Báo macro/micro-F1, precision/recall, PR-AUC (average precision convention), Brier, log loss, ECE 10 equal-width bins, alert fraction, cost, domain slices. Lớp đơn không có PR-AUC/macro-F1; precision/recall undefined là null kèm lý do. Micro-F1 vẫn xác định khi mẫu khác rỗng.
9. CI percentile bootstrap 200 lần theo nhóm là giá trị khởi đầu cho smoke; protocol nghiên cứu phải chốt số bootstrap trước. Evaluator tự tính lại nhóm bảo thủ, không tin group_id do caller đưa vào. Bootstrap bỏ lượt chỉ có một lớp, báo số lượt hợp lệ/bỏ qua, CI là có điều kiện cả hai lớp và null nếu không đủ lượt. Seed std mô tả khác biệt training, không phải độ bất định quần thể hoặc split stability.
10. Ablation có: text vs context, bỏ autonomy, calibrated vs raw, ngưỡng 0.5 vs r*. Mô hình đa nhiệm/encoder, paired significance, cost sensitivity, leave-one-domain-out, external corpus và wording perturbation chưa được triển khai/chạy; không đánh dấu đã đánh giá.
11. Threat/control coverage và usability chưa có independent reference. Để null/chưa đánh giá; mapping unreviewed không được tính validated. Không đo residual risk bằng tắt rule.

Các seed/split/cost nêu trên là cấu hình ứng viên để nhóm duyệt trước thực nghiệm chính; chưa dùng test nghiên cứu để chọn chúng. Raw-vs-calibrated Brier/log loss có thể so trực tiếp; decision cost của raw score tại ngưỡng calibrated không phải so sánh vận hành công bằng, dùng variant uncalibrated với r* riêng cho kết luận đó.

Report tĩnh hiện cho phép rebuild trong cùng thư mục `report/`; model, threshold và test result vẫn từ chối ghi đè. Báo cáo rebuild chưa có input-hash guard riêng; cần giữ nguyên artifact nguồn và kiểm tra manifest trước khi dùng để nộp.
