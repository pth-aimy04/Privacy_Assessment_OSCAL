# Tiến độ khắc phục phần nghiên cứu còn thiếu

Theo yêu cầu mới, tạm hoãn bổ sung hình/bảng trình bày. Các việc dưới đây xử lý dữ liệu và thực nghiệm cốt lõi, không phát triển UI/ứng dụng.

## Đã thực hiện trong đợt này

1. Thêm đối chứng segment_wide trần 24.000 đặc trưng; chạy 30 bundles thật trên cùng records/splits với 90 bundles v1. Không sửa v1. Mỗi model có calibrator/r* riêng chọn từ development và khóa trước test. Khóa config, source snapshot, dependency hash và environment tự động cho mọi run mới.
2. Audit frozen OOF: integrity model/lock/threshold, class metrics, native macro/micro, primary paired source-group bootstrap, sensitivity chi phí với ngưỡng cố định, source-group diagnostics và runtime/RSS. Lưu mọi seed, không chọn kết quả đẹp. Không tạo thêm biểu đồ hoặc bảng báo cáo.
3. Thu thập bốn tài liệu thật của Microsoft, Zoom, Dropbox: 286 đơn vị, 277 text groups. Hash byte nguồn, parse nội dung, giữ locator/context, xử lý encoding và exact duplicates. Re-extract snapshot để kiểm chứng. Hai agency URLs bị lỗi được ghi đúng trạng thái chưa tải.
4. Tạo sáu PIA candidate chains có evidence anchors khớp duy nhất; kiểm tra OSCAL ID/title/hash; có flow, trust boundary, điều kiện, threat/control và guidance ứng viên. Không suy residual risk từ điểm heuristic.
5. Chuẩn bị hai worksheet chưa có nhãn, codebook và CLI kiểm tra/tính priority agreement khi có người chấm thật. Guard từ chối file trống, metadata nguồn sai, reviewer trùng và coverage thiếu.
6. Chuẩn bị queue 140 lỗi FP/FN thực để đọc. Nhận xét định tính của trợ lý tách khỏi nhãn tham chiếu; không sửa annotation xuất bản theo output mô hình.

## Cần bằng chứng/nhân lực để đóng phần còn lại

- Hai người đọc độc lập phần corpus PIA đã triage; giữ nhãn gốc, đo agreement, phân xử và chốt rubric. Bốn tài liệu chưa đủ huấn luyện risk model có khả năng khái quát: cần mở rộng nguồn/tổ chức thật hoặc giới hạn tuyến B thành case study.
- Người có năng lực privacy/control review sáu candidate chains và reference threats/controls để tính precision/coverage/traceability correctness. Chỉ ID existence không đủ. Nếu thiếu deployment evidence, residual risk giữ unknown.
- Usability cần tác vụ và người tham gia thật; không thể thay bằng simulation hoặc runtime. Nếu không triển khai được, ghi rõ chưa đo và đề nghị giảng viên chấp thuận phạm vi case study.
- Kiểm tra corporate-parent ownership, taxonomy crosswalk trước external transfer; không chuyển các category gần tên thành cùng ground truth.
- Encoder/PrivBERT và class-weight sensitivity chưa chạy. Chỉ thêm sau khi khóa protocol/tài nguyên và ghi rõ tính exploratory trên corpus đã xem; không tự coi đây là paper WFH classifier reproduction.
- Hoàn thiện tổng quan có hệ thống, báo cáo 20–30 trang, slide và các hình/bảng sau khi phạm vi đánh giá được chốt. Không tự nhận đã đọc hết survey hoặc liệt kê mọi gap chỉ từ một audit.

Các mục cần người thật vẫn đang mở. Không ghi “hoàn tất toàn bộ dự án” khi chưa có bằng chứng tương ứng.

Tài liệu thực thi: [PIA collection](pia_evidence_protocol.md), [codebook](pia_review_codebook.md), [capacity follow-up](capacity_followup_protocol.md), [giới hạn cập nhật](limitations.md). Metadata/artifacts nhỏ ở `data/evidence/pia-v1/` và `docs/implementation/followup-20261214/`; raw text/model artifacts giữ local.
