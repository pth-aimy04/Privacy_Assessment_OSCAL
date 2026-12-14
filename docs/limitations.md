# Giới hạn hiện tại

Cập nhật 14/12/2026: đã chạy 90 bundles native MAPP EN/OPP-115 và 30 bundles segment_wide trên 7.736 đoạn thật. Không dùng giả lập trong thực nghiệm. Xem [protocol native](native_policy_protocol.md), [đối chứng bổ sung](capacity_followup_protocol.md) và [corpus PIA](pia_evidence_protocol.md).

- Dự đoán annotation category, chưa dự đoán xác suất tổn hại/sự cố/vi phạm. Corpus lịch sử chưa đại diện WFH năm 2026. Paper gốc là survey, raw participant data không công khai.
- Bốn tài liệu tải được có 286 đơn vị trích xuất, 277 text groups chưa review. Hai nguồn agency trong registry chưa tải được. Đây là convenience collection nhỏ, chưa có nhãn rủi ro hoặc đủ provider groups để huấn luyện/test PIA classifier.
- Sáu evidence-flow-threat-control-guidance chains là đề xuất có nguồn, chưa được chuyên gia xác nhận. Hash/locator/control-ID đúng chưa chứng minh relevance, triển khai hoặc hiệu lực. Residual risk, validated coverage và usability chưa đo.
- Chưa có hai bộ nhãn độc lập, adjudication hoặc người tham gia usability. Workpack trống/code agreement chỉ chuẩn bị phương pháp; không tự tạo reviewer, kappa hoặc SUS.
- Grouping theo source host/document và lexical similarity, chưa audit corporate-parent ownership, toàn bộ semantic duplicates hoặc annotation noise. Không khẳng định dữ liệu sạch tuyệt đối.
- segment_wide cân bằng maximum feature budget với context, chưa cân bằng mọi khác biệt capacity. Context không thắng nhất quán. Chưa chạy encoder/PrivBERT, class-weight ablation hoặc external transfer có taxonomy crosswalk độc lập.
- r* chọn trong development, khóa trước test. Sensitivity thay chi phí đánh giá, giữ nguyên r*. Chi phí FN/FP chưa đo tại tổ chức.
- Ba seeds chủ yếu kiểm tra repeatability mô hình tuyến tính. Bootstrap source groups không refit; CI exploratory chưa điều chỉnh multiple comparisons. Follow-up thiết kế sau khi xem v1 cần holdout mới nếu muốn kết luận xác nhận.
- Source slices chưa là demographic fairness; không suy protected attributes từ policy.
- Runtime/RSS sau fit chưa là benchmark phần cứng chuẩn hóa hoặc peak RAM. Đã kiểm tra Windows/Python 3.13.2, chưa chứng minh đa nền tảng. Nếu thêm encoder cần audit contamination.

Những phần cần bằng chứng mới/người đánh giá thật chưa thể đánh dấu hoàn tất bằng unit tests. Tạm hoãn biểu đồ/bảng trình bày theo yêu cầu mới; giữ nguyên các hình cũ và tập trung dữ liệu, thực nghiệm, kiểm tra và protocol.
