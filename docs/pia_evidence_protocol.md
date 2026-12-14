# Protocol case study PIA có bằng chứng

Hiện dùng phương pháp mô tả: không gán nhãn mới, không huấn luyện PIA risk model, không tạo người đánh giá hoặc kappa. Xem [phạm vi](research_scope.md) và [sáu case đã dựng](../reports/pia-case-study-v1/README.md).

## Nguồn và chất lượng

Đợt pia-20261214-v2 tải bốn tài liệu Intune visibility, OneDrive privacy, Zoom Privacy Statement và Dropbox Privacy Policy. Có 286 đơn vị trích xuất, 277 chuỗi khác nhau, ba providers. Đây là inventory để đọc nguồn, không là benchmark rủi ro hoặc 277 tình huống độc lập.

Registry còn FTC/DOL chưa tải được (404/403); SEC/Reginfo thay thế đã gặp 403/timeout. Web-tool đọc được nội dung không có nghĩa downloader đã lấy được snapshot. Collection completed=false phản ánh chưa tải đủ registry; sáu case chỉ dùng snapshot có thật, không đòi phục dựng nguồn thiếu. OneDrive được giữ làm nguồn hỗ trợ, chưa dùng trực tiếp trong sáu case.

HTML parser lấy vùng nội dung, bỏ scripts/navigation; Learn dùng div.content. Giữ heading/list items và context để tránh hiểu ngược phủ định/điều kiện. UTF-8 hoặc Windows-1252 fallback được ghi metadata. Exact text nhóm theo SHA; vẫn giữ appearances và locators. Không khẳng định semantic dedup hoặc noise bằng zero.

## Phân tích và kiểm tra

Hai case cho mỗi miền được chọn có chủ đích theo proposal/analysis config. Mỗi case tách documented statement, analytical flow/trust boundary/điều kiện, conditional threat hypotheses, candidate controls với rationale/evidence needed, guidance và unknown. Không chuyển chúng thành category labels hoặc numeric risk targets.

Builder re-extract snapshot, so byte/source/text hashes, kiểm tra anchor khớp duy nhất, domain và catalog control ID/title. Phải có reason cho từng threat, điều kiện và open questions; thiếu thì từ chối. Các checks xác nhận structural integrity, chưa xác nhận expert correctness, comprehensive threat/control coverage hoặc hiệu lực triển khai.

```powershell
.venv/Scripts/python.exe scripts/dt102.py verify-pia --collection data/processed/pia-20261214-v2 --raw-directory data/raw/external/pia-20261214-v2
.venv/Scripts/python.exe scripts/dt102.py build-pia-case-study --collection data/processed/pia-20261214-v2 --raw-directory data/raw/external/pia-20261214-v2 --output reports/pia-case-study-NEW
```

Output bất biến gồm README, case_study.json và manifest hash inputs/code/artifacts. Không công khai toàn văn policy. Snapshot web thay đổi thì tải thành version mới; không sửa checksum cũ. Lệnh collect-pia có bounds và trả code 2 nếu một nguồn thất bại, giữ snapshot thành công/manifest lỗi.

Không có human agreement, usability study, observed deployment controls hoặc residual-risk scores. Các mục đó được ghi chưa đánh giá theo phạm vi hiện tại; không phải lý do tạo nhãn giả hoặc tự gọi analyst hypotheses là gold standard.
