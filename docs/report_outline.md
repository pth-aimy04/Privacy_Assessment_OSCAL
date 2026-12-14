# Bố cục báo cáo cuối kỳ theo phạm vi mới

Đích 20–30 trang hoặc theo quy định giảng viên; đây là cấu trúc soạn báo cáo, không phải tuyên bố đã hoàn thành luận văn đủ số trang.

1. Bài toán WFH và mục tiêu/RQ: khoảng 2 trang. Phân biệt survey nền tảng, category detection và case study PIA.
2. Paper gốc, survey/tài liệu liên quan và gap có phạm vi: 3–4 trang. Giữ trạng thái đọc thực tế, không gọi tổng hợp hiện có là exhaustive systematic review.
3. Dữ liệu: 3–4 trang. Native archive/annotation semantics, rights, version/hash, cleaning/grouping/leakage và taxonomy riêng; case sources/selection/unknown và agency sources chưa tải.
4. Phương pháp: 3–4 trang. TF-IDF/logistic BCE/L2, context/budget variants, nested group CV, Platt, validation r* và fixed-threshold sensitivity. Phân biệt v1 với follow-up exploratory sau khi xem v1.
5. Thực nghiệm native: 4–5 trang. Macro/micro/class metrics, PR-AUC/calibration/cost, group CIs, ablation/seed/fold behavior, lỗi và tài nguyên; không chọn seed đẹp hoặc sửa ngưỡng test.
6. Sáu case PIA: 4–5 trang. Hai case mỗi miền, source evidence → flow/boundary → conditional threat → candidate controls/guidance → missing deployment evidence. Không gọi đây là dataset có nhãn hoặc expert validation.
7. Thảo luận, ethics, giới hạn và kết luận: 2–3 trang. Không có demographic fairness/usability/control effectiveness/observed residual-risk measurements; nêu đóng góp thực và tiêu chí đề gốc chưa kiểm chứng.

Gói nộp gồm mã sạch/lock/README/commands, manifests và artifact dẫn xuất hợp pháp; full raw policies/model bundles giữ local. Slides/video có thể mô tả quy trình và kết quả, không trình diễn ứng dụng. Biểu đồ/bảng xuất từ số liệu thật sau khi chốt phần nội dung, không dùng dữ liệu mô phỏng để lấp chỗ trống.

Bộ hình/bảng đã dựng: [research pack](../reports/research-pack-v1/README.md), [mapping hình với chương và diễn giải kết quả](figures_and_tables.md).
