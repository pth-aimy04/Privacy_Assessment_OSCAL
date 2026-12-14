# Phiếu tái lập chọn lọc paper DT102

Nguồn: [bài xuất bản DOI 10.1093/cybsec/tyaf010](https://doi.org/10.1093/cybsec/tyaf010), [bản tác giả v2](https://arxiv.org/html/2407.10094v2). Phải đối chiếu lại khác biệt bản xuất bản khi viết báo cáo cuối.

| Mục | Tóm tắt |
|---|---|
| Bài toán | Trải nghiệm xâm phạm privacy, khó chịu, tổn hại và hành vi bảo vệ khi WFH |
| Thiết kế | Khảo sát tình huống, screening và main survey; 214 người lao động tại Mỹ; 14 tình huống âm thanh/video/dữ liệu/quyền tự chủ |
| Phân tích | Thống kê mô tả, Chi-square, Cramer's V; Template Analysis cho câu hỏi mở |
| Giả định cần kiểm tra | Hồi tưởng chính xác; hiểu tình huống; mẫu có thể đại diện; cảm nhận khác với sự cố và tổn hại khách quan |
| Raw access | Cập nhật 14/12/2026: Data Availability của nhà xuất bản xác nhận không chia sẻ công khai vì ethics/privacy; không dựng dữ liệu cá nhân từ bảng tổng hợp |
| Phạm vi tái lập | Phân tích thiết kế/bảng hỏi và tái tính thống kê tổng hợp khi có dữ liệu phù hợp; không tuyên bố đã tái lập participant-level results |

## Hạn chế cần đưa vào phiếu đọc

1. Phạm vi Mỹ và khác biệt văn hóa/chính sách khi chuyển bối cảnh.
2. Tuyển Prolific có thể thiên lệch mẫu.
3. Tự khai có recall/social-desirability bias.
4. Khoảng hồi tưởng dài.
5. Follow-up chỉ một tình huống đáng nhớ.
6. Không hỏi loại phần mềm hội nghị.
7. Chưa xét sâu nghề nghiệp.

## Đóng góp khác của nhóm

Đã thực hiện nhận diện native policy categories trên MAPP EN/OPP-115, kiểm tra context, feature budget, calibration và ngưỡng khóa từ development. Phần PIA là sáu case mô tả có nguồn và conditional threat/control/guidance analysis. **Không tự tạo nhãn PIA hoặc huấn luyện priority/risk classifier.** Hash/locator/OSCAL integrity không là expert correctness hoặc usability. Đây là mở rộng nghiên cứu, không phải classifier trong paper. Không so F1 với tỷ lệ trải nghiệm/khó chịu của survey.
