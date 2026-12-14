# Tiến độ theo phạm vi đã điều chỉnh

Hiện hành: [scope](research_scope.md). Dự án dùng annotation xuất bản của MAPP/OPP-115 và PIA case study có bằng chứng; không tạo nhãn mới, không cần quy trình hai reviewer hoặc kappa. Lịch sử gán nhãn cũ được lưu để truy vết, không phải việc còn thiếu bắt buộc của workflow mới.

## Đã có

1. Native import/quality/grouping trên 7.736 đoạn thật, source hashes/CRC và original annotation provenance.
2. 90 bundles prior/segment/context và 30 bundles segment_wide: năm outer group folds, seeds 42/43/44; train-only tuning, calibration và r* tách biệt trước test.
3. Frozen OOF metrics, paired exploratory bootstrap, sensitivity chi phí với r* không đổi, source-group diagnostics, runtime/RSS và 140 lỗi FP/FN chờ đọc sâu. Tám analyst hypotheses được lưu riêng, không sửa nhãn gốc.
4. Bốn tài liệu PIA/support/policy thật, 286 đơn vị trích xuất và 277 text groups; snapshot re-extraction và source/locator hashes. Chúng không là benchmark PIA có nhãn.
5. Sáu case ở [báo cáo PIA](../reports/pia-case-study-v1/README.md), tách nguồn–flow–conditional reasoning–controls–guidance–unknown. Control ID/title có kiểm tra, relevance/effectiveness chưa độc lập kiểm chứng.
6. CLI hiện chỉ có native benchmark và evidence-case commands. Không còn lệnh tạo worksheet, tính kappa hoặc scenario/risk/smoke training. Workpacks cũ giữ trong backup ngoài project; source/text/model artifacts không push.

## Công việc tiếp theo trong phạm vi hiện tại

Đã hoàn thành [bộ trình bày từ dữ liệu thật](../reports/research-pack-v1/README.md): 27 biểu đồ, 8 sơ đồ và 20 bảng. Có source hashes, captions, source pointers, định dạng vector và lệnh tái lập; không đổi model/ngưỡng để tạo hình. [Hướng dẫn sử dụng](figures_and_tables.md).

- Hoàn thiện tổng hợp literature có trạng thái đọc rõ và thảo luận kết quả; không tuyên bố đã bao quát mọi research gap.
- Biên soạn báo cáo 20–30 trang và slides bằng bộ hình/bảng đã dựng, giữ cả kết quả context không thắng nhất quán.
- Rà soát diễn giải lỗi và thống nhất terminology; analyst error notes chưa là ground truth mới.
- Giữ các giới hạn: source parent ownership, semantic duplicates, annotation noise, historical corpora, capacity và post-hoc follow-up. Encoder hoặc external transfer chỉ là mở rộng tùy chọn, không tự thêm để thay task.

Usability, deployment effectiveness, expert mapping correctness và demographic fairness không được đo; ghi như giới hạn, không mô phỏng hoặc tự điền kết quả. Không cần tự gán nhãn mới để hoàn thành hai tuyến nghiên cứu đã chọn.
