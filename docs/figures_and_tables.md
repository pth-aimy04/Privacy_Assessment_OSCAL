# Hình, sơ đồ và bảng phục vụ báo cáo cuối kỳ

[Mục lục đầy đủ: 27 biểu đồ, 8 sơ đồ, 20 bảng](../reports/research-pack-v1/README.md). Đây là số nội dung độc lập; PNG/SVG/CSV/Markdown/Mermaid không được đếm thành nhiều kết quả khác nhau.

## Chọn nội dung theo chương

- Dữ liệu: T01–T02/T14 về nguồn, phiên bản, checksum, quyền và số mẫu; F01–F03 và F13–F15 về phân bố, độ dài, co-occurrence. Counts lấy sau dedup; không coi annotation category là tỷ lệ sự cố thực tế.
- Phương pháp: D01 hai tuyến nghiên cứu, D02 mô hình/budget, D03 nested group CV và khóa ngưỡng, D04 provenance. T15 so sánh bốn phương án; T16 nói rõ các task không thể so trực tiếp với survey paper.
- Kết quả tổng thể: F04/F16 và T04/T05. T03 giữ đủ từng nhãn, mode và seed; không lấy seed tốt nhất. Macro là mean positive-class F1, không phải accuracy/binary macro-F1.
- Từng nhãn và lỗi: F05/F17, F08/F20, F11/F23, T03/T06. Confusion matrices là primary label seed42; error heatmaps dùng trung bình counts cả ba seeds. Không suy nguyên nhân lỗi chỉ từ FP/FN.
- Calibration và quyết định: F06/F18 PR, F07/F19 reliability, F27 raw–Platt Brier; T20 ghi occupied-bin counts. F09/F21 là các r* đã khóa; F12/F24/T08 thay assumed FN cost nhưng giữ nguyên r*. Không gọi đây là tối ưu lại ngưỡng theo test.
- Ổn định và chi phí: F10/F22 outer-fold heterogeneity, F26/T07 exploratory paired source-group CI; F25/T10 runtime/RSS. Seed std và fold spread không phải confidence interval; RSS sau fit không phải peak RAM. Runtime v1/follow-up khác thời điểm, không suy tốc độ tối ưu từ chênh lệch nhỏ.
- PIA: D05 chuỗi evidence–flow–conditional threat–candidate control–guidance; D06 BYOD, D07 video meeting, D08 cloud storage. T12 truy vết sáu case, T13 controls/implementation evidence còn thiếu. Dashed flows là phân tích có điều kiện, không là traffic đo được hoặc sự cố quan sát.
- Thảo luận giới hạn: T17 và [scope](research_scope.md). Không thay validated mapping coverage, control effectiveness, residual risk hoặc usability bằng số case/ID hợp lệ.

## Các kết quả cần giữ nguyên khi trình bày

Ở calibrated operating points, native macro-F1 mean ba seeds: MAPP context 0,648660, segment 0,617519, segment_wide 0,621792; OPP context 0,673197, segment 0,685314, segment_wide 0,688008. Context không thắng nhất quán. segment_wide là follow-up exploratory sau khi xem v1, chưa phải confirmation trên holdout mới.

Ví dụ sự khác nhau giữa F1 và chi phí: primary OPP seed42, segment_wide F1 0,733906 và cost 1.360; context F1 0,709613 và cost 1.338 với FN:FP=5:1. Vì mục tiêu chọn r* là chi phí, F1 cao hơn không tự đồng nghĩa cost thấp hơn. Không diễn giải cost giả định thành tổn thất tiền bạc hay tổn hại privacy đo được.

Case counts là mô tả thiết kế: sáu case chọn có chủ đích, hai mỗi miền; bốn tài liệu tải được, ba nguồn dùng trực tiếp trong case chains. Chưa có independent mapping evaluation hoặc usability. Nguồn chưa tải được vẫn có trạng thái thất bại ở T14, không bị thay bằng dữ liệu dựng.

T09 giữ tên cột gốc từ fold metrics: `macro_f1` ở đó là binary macro-F1 của từng nhãn. Native multilabel macro positive-F1 của toàn taxonomy được báo ở T04/T05; không tráo hai loại macro-F1 khi viết kết luận.

## Dùng và tái lập

PNG dùng để xem/chèn nhanh; SVG giữ vector cho xuất bản. Các heatmap nhiều nhãn và bảng rộng nên đặt trang ngang hoặc phụ lục, giữ kích thước chữ đọc được; không ép mọi hình vào cùng một cột nhỏ. CSV giữ số đầy đủ, Markdown giúp đọc bảng; không làm tròn CSV gốc theo con số trong hình.

Lệnh dựng pack nằm trong README của pack. Kiểm tra độc lập số liệu:

```powershell
.venv/Scripts/python.exe scripts/verify_research_pack.py --pack reports/research-pack-v1 --prepared data/processed/policies-v1 --reference results/real-policies-20261214-v1 --followup results/real-policies-capacity-20261214-v1 --output results/research-pack-verification-NEW.json
```

Verifier đối chiếu nhãn thật, frozen predictions/thresholds, confusion/F1/AP/Brier/cost, native aggregates, sensitivity, tài nguyên và hashes. Không huấn luyện hoặc chọn lại ngưỡng. Verification hiện có ở [nhật ký kiểm chứng](implementation/research-pack-20261215.json).
