# Data card — native benchmark và tài liệu case study

## Dữ liệu có nhãn cho học máy

MAPP EN v1.0: 64 documents, 3.976 segments, First Party/Third Party. OPP-115 v1.0: 115 documents, 3.792 segments trước lọc, 3.760 giữ lại, mười native categories trong consolidation threshold-0.5. Tổng 7.736 đoạn thật. Dùng nhãn tác giả đã công bố, không tạo priority/risk labels mới.

Task là nhận diện annotation categories trong văn bản, kể cả các phát biểu có điều kiện/phủ định theo scheme gốc; không suy category đồng nghĩa hành vi đã xảy ra. Hai taxonomy dùng head/task riêng. MAPP German, PrivacySpy và PIA cases không vào train/test native.

Giữ archive SHA256/CRC, locators và annotation provenance. Source-host/document grouping và exact/near document audit giảm known leakage; corporate parents/semantic paraphrases chưa được xác minh hết. Loại 32 target records lặp xuyên groups, không sửa nhãn theo dự đoán. Không khẳng định dữ liệu hết nhiễu. Native CV khác published benchmark split; không claim leaderboard reproduction.

## Tài liệu không gán nhãn cho case study

Bốn snapshot tải được: Intune, OneDrive, Zoom và Dropbox. 286 đơn vị trích xuất/277 text groups chỉ là evidence inventory, không là người tham gia/sự cố độc lập. Sáu case được chọn có chủ đích từ ba nguồn; OneDrive là tài liệu hỗ trợ chưa dùng trực tiếp trong sáu chuỗi. FTC/DOL không tải được được ghi rõ và loại khỏi case.

Nguồn có hash, URL sau redirect, thời điểm, locator và điều khoản. Snapshot/text giữ local. Phân biệt source assertion, analytical flow, conditional threat hypothesis, candidate control và unknown; không có nhãn supervised mới hoặc số đo usability/residual risk. Byte/hash/ID checks không thay expert relevance evaluation.

## Quyền và môi trường

Không relicense policy/annotation của bên thứ ba. Corpus readmes quy định research/teaching/scholarship, attribution/noncommercial; raw/full-text/model artifacts không đưa lên Git. OSCAL catalog 5.2.0, schema version 1.2.2, 1.196 IDs, pin/CC0 theo manifest chỉ áp dụng knowledge reference đó. Metadata nguồn và số liệu dẫn xuất được giữ để tái lập.

Môi trường Windows/Python 3.13.2 khóa requirements; source/case/split/config hashes được lưu. Stub inputs chỉ dùng trong unit tests, không thành kết quả nghiên cứu. Không có khảo sát người dùng hoặc nhãn mới từ AI.
