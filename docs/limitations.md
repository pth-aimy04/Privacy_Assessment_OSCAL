# Giới hạn và phần chưa hoàn tất

**Cập nhật 14/12/2026:** đã có baseline thật trên native MAPP EN/OPP-115 (90 bundles), xem [kết quả](native_policy_results.md) và [protocol](native_policy_protocol.md). Nội dung bên dưới mô tả giới hạn giai đoạn scenario cũ; các dòng “chưa chạy OPP/MAPP/chưa có model nghiên cứu” đã được thay thế bởi kết quả native. Corpus PIA riêng, expert controls, residual risk và usability vẫn chưa có bằng chứng độc lập. Model hiện dự đoán nhãn practice, không dự đoán harm/risk.

## Có thể xác minh bằng mã

Không còn UI; dữ liệu/quy tắc legacy được lưu ngoài project; OSCAL khóa checksum; pipeline có guard annotation/synthetic, group splits, train-only transforms, calibration, ngưỡng riêng, test read-only, run IDs, metrics, log và hình tĩnh.

## Chưa có bằng chứng thực nghiệm khoa học

- Chưa có pilot được người chấm độc lập, nên chưa có model huấn luyện từ dữ liệu nghiên cứu hoặc hiệu năng có thể đưa vào báo cáo kết luận.
- Smoke fixture intentionally easy và có quan hệ template-label; điểm cao chỉ xác nhận plumbing. Không dùng nó làm bộ dữ liệu đóng góp, prevalence hoặc bằng chứng mô hình tốt.
- Mô hình hiện là các baseline tuyến tính và biến thể context; chưa có novelty về neural architecture, encoder/multitask hoặc threat prediction học máy.
- Chưa chạy PrivacyGLUE/OPP-115/MAPP, leave-one-domain-out, paired significance, cost sensitivity, perturbation/split stability, hoặc đánh giá công bằng nhân khẩu học.
- Candidate controls và hướng dẫn vẫn cần chuyên gia; traceability là cấu trúc, chưa phải explanation faithfulness. Chưa có validated control coverage, residual risk, usability.
- Auto dedup dùng nội dung/quan hệ và tương đồng lexical; không bảo đảm loại hết nhiễu hoặc semantic duplicate. Nguồn ít provider có thể không phù hợp 5-way split.
- Có thể tồn tại contamination ở pretrained encoder nếu thêm sau này. Bộ lock môi trường hiện kiểm tra trên Windows/Python 3.13.2; chưa chứng minh đa nền tảng.

Các điểm trên là phần nghiên cứu cần tiếp tục sau khi có dữ liệu. Không báo Task 3–6 hoàn tất về mặt nghiên cứu chỉ vì test phần mềm đạt.
