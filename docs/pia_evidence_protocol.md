# Corpus bằng chứng PIA: phạm vi thực tế

Đợt `pia-20261214-v2` tải được bốn tài liệu: Intune device visibility, OneDrive privacy, Zoom Privacy Statement và Dropbox Privacy Policy. Snapshot và toàn văn trích xuất giữ local, không đưa lên Git. Mỗi nguồn có URL cuối sau redirect, thời điểm UTC, SHA256, định dạng, quyền sử dụng và metadata phiên bản khi đọc được.

Có 286 đơn vị trích xuất, 277 chuỗi khác nhau, ba nhà cung cấp. Đây là đoạn/heading/list item từ tài liệu, **chưa phải 277 tình huống được gán nhãn, người lao động hoặc sự cố độc lập**. Cùng nhà cung cấp vẫn là cùng lineage. Bốn tài liệu không đủ để huấn luyện/test classifier PIA có khả năng khái quát đáng tin cậy. Chưa chia train/test hoặc chuyển nhãn MAPP/OPP thành risk labels.

Hai nguồn institutional PIA trong registry chưa tải được: FTC trả HTTP 404, DOL trả HTTP 403. Nguồn SEC/Reginfo thay thế lần lượt trả 403/timeout khi kiểm tra downloader. Công cụ web đọc được nguồn không đồng nghĩa đã có snapshot local. `completed: false` phản ánh việc chưa tải đủ registry; workpack phần đã tải kèm danh sách nguồn thiếu. Không dựng nội dung thay thế.

FTC có bản [Reviewed November 2025](https://www.ftc.gov/system/files/ftc_gov/pdf/Microsoft-365-PIA.pdf), khác URL February 2025 cũ. [PIA SEC](https://www.sec.gov/files/pia-m365.pdf) chỉ là nguồn đã đọc qua web, chưa đưa vào corpus local.

## Tái lập

```powershell
.venv/Scripts/python.exe scripts/dt102.py collect-pia --registry configs/pia_sources.json --raw-output data/raw/external/pia-NEW --output data/processed/pia-NEW
.venv/Scripts/python.exe scripts/dt102.py verify-pia --collection data/processed/pia-20261214-v2 --raw-directory data/raw/external/pia-20261214-v2
.venv/Scripts/python.exe scripts/dt102.py prepare-pia-review --collection data/processed/pia-20261214-v2 --output data/processed/pia-review-NEW
.venv/Scripts/python.exe scripts/dt102.py build-pia-candidates --collection data/processed/pia-20261214-v2 --output data/processed/pia-candidates-NEW.json
```

`collect-pia` trả exit code 2 khi thiếu nguồn, giữ snapshot thành công và manifest lỗi. Website thay đổi thì lần tải sau là snapshot mới; không giả định hash cũ. Không ghi đè collection. `verify-pia` kiểm tra byte snapshot, trích xuất lại và đối chiếu locator/text hash.

Parser bỏ scripts/navigation. Microsoft Learn dùng vùng `div.content` để loại toolbar/thông báo quyền truy cập; giữ list item ngắn về loại dữ liệu. Decode UTF-8 hoặc fallback Windows-1252 có metadata. Trùng chính xác nhóm theo text hash, vẫn giữ mọi appearance gốc. Chưa loại semantic duplicates; heading, boilerplate và đoạn không liên quan cần triage, không mặc nhiên là bằng chứng hợp lệ.

## Mức kết luận

Sáu đề xuất trong `configs/pia_candidate_proposals.json` trỏ đến đoạn thật bằng anchor khớp duy nhất. Artifact chứa evidence ID, source/text hash, locator, luồng dữ liệu, điều kiện, trust boundary, threat/control và hướng dẫn ứng viên. ID/title controls đối chiếu catalog OSCAL đã khóa hash.

Đây là `analyst_proposal_unreviewed`. Policy là tuyên bố nhà cung cấp, chưa chứng minh runtime. Không gán vi phạm pháp luật hay hiệu lực control từ ID tồn tại. Residual risk, validated coverage và usability đều null.

Nguồn trực tiếp: [Intune](https://learn.microsoft.com/en-us/intune/user-help/enrollment/data-visibility), [OneDrive](https://learn.microsoft.com/en-us/sharepoint/onedrive-privacy-security-overview), [Zoom](https://www.zoom.com/en/trust/privacy/privacy-statement/), [Dropbox](https://www.dropbox.com/privacy). Dropbox thông báo bản mới hiệu lực 01/01/2027; không dùng bản sắp hiệu lực như chính sách hiện hành ngày 14/12/2026. Cấu hình/điều khoản tổ chức cần được kiểm tra riêng.
