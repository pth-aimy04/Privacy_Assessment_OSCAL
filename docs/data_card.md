# Data card — native policy corpora và corpus PIA đang phát triển

Cập nhật thực thi 14/12/2026: đã nhập/chạy native MAPP EN và OPP-115 trên 7.736 đoạn thật, 90 bundles; xem [kết quả](native_policy_results.md) và [protocol](native_policy_protocol.md). Corpus PIA riêng của nhóm vẫn cần nhãn độc lập. PrivacySpy mới audit, không tham gia run. Fixture/ví dụ không thuộc scientific evaluation.

- Owner: nhóm DT102; chưa gán tác giả thay người dùng.
- Phạm vi: video_meeting, byod, cloud_storage.
- Trạng thái: native annotations công bố của tác giả cho MAPP/OPP; chưa có pilot PIA riêng được hai người chấm độc lập.
- Đầu ra hiện tại: xác suất nhãn thực hành dữ liệu native. Nhãn ưu tiên PIA mới còn pending; không phải xác suất sự cố hay chứng nhận tuân thủ.
- Bộ 120 fixture file và 9 pilot candidates do trợ lý tạo đã chuyển ra kho lưu ngoài project; chỉ còn stub/unit-test inputs trong tests, không tham gia native experiment.
- Quyền phân phối: không tự cấp giấy phép thay chủ sở hữu nguồn. LICENSE của OSCAL chỉ áp dụng nguồn OSCAL; đọc điều khoản từng corpus.
- Noise: chưa thể bảo đảm không còn nhiễu; báo schema errors, duplicates, nguồn và bất đồng thay vì nói dữ liệu hoàn toàn sạch.
- Nhóm chia tập: document/provider/scenario-family, exact text và near duplicates đủ dài; dịch/paraphrase phải khai báo cùng family. So khớp lexical không bảo đảm phát hiện semantic paraphrase, cần rà soát con người.
- Giới hạn: unknown bị loại khỏi supervised fitting nhưng phải báo tỷ lệ; nguồn/ngôn ngữ có thể thiên lệch; domain slice không chứng minh fairness nhân khẩu học.
- Native run dùng nested group CV theo protocol mới; split 60/10/10/10/10 cũ chỉ thuộc scenario pipeline lịch sử, không dùng trong native run.
