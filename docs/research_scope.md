# Phạm vi chính thức: nhãn native và PIA case study

Người dùng đã lựa chọn phạm vi này: dùng nhãn sẵn có MAPP/OPP-115; không tạo dataset nhãn PIA mới. Cấu hình `configs/research_scope.json` được kiểm tra bởi CLI, native runner và case-study builder. Quy trình reviewer/kappa, priority classifier và các lệnh scenario/smoke đã rút khỏi CLI chính. Các kết quả lịch sử không bị chỉnh sửa.

## Mục tiêu và đối tượng

Nhận diện category thực hành dữ liệu trong policy tiếng Anh, kiểm tra tác dụng của ngữ cảnh, calibration và ngưỡng vận hành. Đối tượng thống kê là policy segment có annotation công bố, được chia theo source/document groups. Kết quả không là xác suất harm hoặc prevalence WFH hiện hành.

Phần DT102 đúng miền là phân tích sáu case có nguồn thuộc video meeting, BYOD và cloud storage. Đối tượng là tuyên bố trong tài liệu công khai, không phải đo deployment, người dùng hoặc sự cố. Không dùng case, analyst reasoning, control IDs hoặc guidance làm supervised labels/features.

## Câu hỏi nghiên cứu

- RQ1: ngữ cảnh lân cận có cải thiện native category detection so với segment-only trên cùng group splits? Đối chứng segment_wide giúp xem xét maximum feature budget; chưa cô lập mọi yếu tố semantic capacity.
- RQ2: raw/Platt khác nhau thế nào về Brier, log loss và calibration; r* chọn từ development khác ngưỡng 0.5 ra sao về chi phí/cảnh báo? Chi phí FN/FP là giả định, sensitivity giữ nguyên r* đã khóa.
- RQ3: kết quả thay đổi thế nào theo nhãn, seed, source group, corpus và ngân sách đặc trưng? Báo cả kết quả xấu, CI exploratory và chi phí tính toán; không gọi source slices là demographic fairness.
- RQ4: có thể tổ chức bằng chứng công khai thành các chuỗi source–flow–threat hypothesis–candidate control–guidance với điều kiện và unknown tường minh như thế nào? Câu hỏi mô tả phương pháp, không kiểm chứng độ đúng mapping độc lập.

RQ/phạm vi hiện tại được diễn đạt lại sau khi có v1; không gọi đây là preregistration trước mọi kết quả. Config v1 và các ngưỡng được khóa trước test từng vòng; segment_wide/case study là follow-up exploratory sau khi xem v1.

## Mô hình và đầu ra

Prior; segment TF-IDF + independent L2 logistic heads; context với nhánh segment và nhánh previous/next text; segment_wide có trần 24.000 đặc trưng. Target là nhãn gốc từng corpus. Loss mỗi head là logistic/binary cross-entropy với L2 do C điều khiển theo scikit-learn đã khóa phiên bản. Không có neural architecture novelty claim.

Mỗi model/head có calibrator và r* riêng, không dùng test để fit/tune/calibrate/chọn ngưỡng. Labels thiếu development support phải báo unavailable và coverage. Không gộp taxonomy MAPP/OPP hoặc so F1 category với tỷ lệ survey WFH.

## Đánh giá PIA được phép kết luận

Kiểm tra byte snapshot, tái trích xuất, source locator/text hash, control ID/title OSCAL, sự hiện diện của điều kiện/open questions và provenance. Báo số case/tài liệu được chọn như thống kê thiết kế, không như threat/control recall.

Không đánh giá độc lập correctness mapping, validated threat/control coverage, effectiveness, observed residual risk hoặc usability. Residual risk unknown nếu không có deployment evidence. Các mục này là giới hạn của phạm vi đã thu hẹp, không là bước phải tạo người chấm/nhãn để lấp số liệu.

## Đóng góp có thể bảo vệ

Pipeline tái lập trên dữ liệu/nhãn công khai; nested group protocol với calibration/ngưỡng tách riêng; đối chứng ngữ cảnh/ngân sách và phân tích quyết định; case study ba miền có nguồn và điều kiện. Không tuyên bố dataset rủi ro có nhãn mới, state-of-the-art, vượt paper hoặc xác nhận tính an toàn/tuân thủ.

Yêu cầu DT102 ban đầu có coverage/usability. Báo cáo phải nói rõ chúng chưa được kiểm chứng trong thiết kế hiện tại, không đổi tên integrity checks thành các metric đó. Phạm vi lựa chọn của nhóm không phải bằng chứng giảng viên đã chấp thuận mọi tiêu chí thay thế.
