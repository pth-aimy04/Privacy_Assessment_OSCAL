> Cập nhật phạm vi: dùng nhãn native công khai và PIA case study có bằng chứng; không gán nhãn PIA mới. Xem [scope hiện hành](research_scope.md). Những kế hoạch gán nhãn/nhân lực bên dưới là lịch sử, không còn là workflow hiện tại.

# Nguồn dữ liệu và tri thức

Cập nhật thực thi ngày 14/12/2026: MAPP EN và OPP-115 đã tải, kiểm tra và chạy baseline thật; xem [kết quả](native_policy_results.md), [audit nguồn](real_data_sources_2026-12-14.md) và [kế hoạch](superpowers/plans/2026-12-14-real-data-research-plan.md). PrivacySpy chỉ audit, không train. Bảng dưới giữ cấu trúc khảo sát ban đầu; protocol/kết quả native mới là trạng thái ưu tiên khi có khác biệt. Trạng thái truy cập không đồng nghĩa dữ liệu được cập nhật thường xuyên.

| Nguồn | Xuất phát, đơn vị và nhãn | Cập nhật/phiên bản | Quyền sử dụng | Vai trò |
|---|---|---|---|---|
| [Paper DT102](https://doi.org/10.1093/cybsec/tyaf010), [bản tác giả](https://arxiv.org/html/2407.10094v2) | Khảo sát 214 người WFH, 14 tình huống; phụ lục bảng hỏi/kết quả | Paper 2025; thu thập khảo sát 14/11/2023; không phải nguồn cập nhật liên tục | Bản tác giả CC BY 4.0; Data Availability của nhà xuất bản nói dữ liệu không được chia sẻ công khai vì ethics/privacy | Nền tảng vấn đề; không tái dựng phản hồi riêng tư |
| [OSCAL content](https://github.com/usnistgov/oscal-content) | NIST, catalog controls; không có nhãn tình huống/rủi ro | Snapshot 5.2.0, OSCAL 1.2.2; commit/hash trong manifest; ngày prepare là ngày đóng gói local, không phải ngày thu thập gốc | CC0/NIST public domain, LICENSE kèm snapshot | Kho controls duy nhất được đóng gói hiện tại |
| [LINDDUN](https://linddun.org/threats/) | Threat knowledge, câu hỏi/ví dụ; không phải tập ML có nhãn ưu tiên | Tri thức tiếp tục phát triển; phải lưu phiên bản nguồn khi nhập. Có bài cập nhật 2025 | Kiểm tra điều khoản của từng tài nguyên trước khi phân phối lại; hiện chỉ liên kết | Thiết kế codebook và phân tích đe dọa |
| [OPP-115](https://www.usableprivacy.org/data) | CMU và cộng tác, ACL 2016; 115 website policies với annotation thực hành dữ liệu | Trang nguồn cung cấp v1.0; chưa xác nhận đợt bổ sung liên tục | Nghiên cứu/giảng dạy/học thuật, điều kiện phi thương mại theo nguồn; cần trích bài gốc | Benchmark NLP phụ; chưa tải vào dự án |
| [MAPP](https://www.usableprivacy.org/data) | LREC 2022; 155 mobile policies, 64 EN/91 DE | Đã tải/CRC kiểm tra 14/12/2026, corpus v1.0; chưa xác nhận bản cập nhật mới | Annotation có điều kiện nghiên cứu/giảng dạy/phi thương mại và hướng dẫn trích dẫn riêng | Khởi động benchmark nhãn thực; chưa nhập train |
| [PrivacyGLUE](https://github.com/infsys-lab/privacy-glue) | Benchmark bảy nhiệm vụ từ nhiều corpus; không phải bảy bộ nhãn rủi ro DT102 | Bài 2023, repo còn truy cập khi đối chiếu; chưa xác minh lịch cập nhật | Mã GPL-3.0; từng dataset giữ giấy phép gốc | Baseline kỹ thuật BERT/PrivBERT, quy trình benchmark; chưa chạy |
| Tài liệu công khai của nhà cung cấp | Policy, cấu hình chia sẻ, hướng dẫn meeting/BYOD/cloud | Thu thập theo ngày; các bản cùng nhà cung cấp phải cùng nhóm chia tập | Đọc điều khoản; ưu tiên lưu URL, vị trí, dẫn xuất thay vì toàn văn không được phép | Nguồn bộ nhãn mới, chưa thu thập đầy đủ |

## Khi nhập thêm nguồn

Ghi `source_id`, URL chính thức, tác giả/tổ chức, loại tài liệu, version/commit, ngày công bố nếu có, `retrieved_utc`, license/terms URL, quyền phân phối, SHA256 file được lưu và ghi chú cập nhật. Giữ raw nguyên trạng; không ghi đè phiên bản cũ. Với trang động, lưu bản được phép hoặc locator rõ ràng; không bịa checksum khi không có file.

OSCAL JSON/XML/YAML/minified là các biểu diễn của cùng nội dung, không tính như các mẫu độc lập. Các corpus trong PrivacyGLUE có thể chia sẻ tài liệu nguồn; kiểm tra document provenance trước transfer/cross-corpus.
