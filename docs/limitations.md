# Giới hạn theo phạm vi native benchmark + case study

Xem [research scope](research_scope.md). Dự án không tạo nhãn PIA mới và không coi thiếu reviewer là trở ngại phải lấp bằng nhãn AI.

- Mô hình nhận diện category theo annotation gốc, không dự đoán harm, breach hoặc tuân thủ. Historical corpora 2016/2022 chưa đại diện cấu hình WFH năm 2026. Paper WFH gốc là survey, không có classifier cùng task hoặc raw participant data công khai để so trực tiếp.
- Dùng lại split theo source/document groups, chưa audited corporate parents hoặc toàn bộ semantic duplicates/annotation noise. Không khẳng định dữ liệu sạch tuyệt đối hay unseen-company independence.
- Context không thắng nhất quán. segment_wide kiểm soát maximum feature budget, chưa cô lập mọi khác biệt capacity. Chưa có encoder hoặc validated cross-corpus transfer; đây là mở rộng tùy chọn.
- Ba seeds chủ yếu đo repeatability mô hình tuyến tính. Bootstrap frozen predictions theo source groups không refit mô hình; CI exploratory chưa điều chỉnh multiple comparisons. Follow-up sau khi xem v1 chưa là xác nhận trên holdout mới.
- Chi phí FN/FP là giả định; sensitivity giữ nguyên r* chọn trên development, không đo tổn thất thật ở tổ chức. Calibration tốt hơn không tự chứng minh quyết định tốt hơn ở mọi cost.
- Source-group slices không là demographic fairness. RSS sau fit không phải peak RAM; môi trường khóa chưa chứng minh đa nền tảng.
- Sáu PIA case chọn có chủ đích từ tài liệu nhà cung cấp, chưa đại diện incidence hoặc deployed settings. Hai agency sources chưa tải được; không suy nội dung để bổ sung.
- Flow, threat hypotheses, control relevance và guidance là suy luận phân tích có điều kiện, chưa được reviewer độc lập kiểm chứng. Source/locator/control-ID integrity không là validated threat/control coverage.
- Không đo control implementation/effectiveness, observed residual risk hoặc usability. Residual risk unknown; không thay bằng điểm heuristic, runtime hoặc nhân vật giả lập.

Tiêu chí coverage/usability của đề gốc chưa được kiểm chứng. Báo cáo phải mô tả phạm vi đã thu hẹp và các mục chưa đánh giá, không tự coi chúng được thay thế tương đương bởi integrity metrics. Không tuyên bố toàn bộ yêu cầu ban đầu đã đạt chỉ vì tests pass.
