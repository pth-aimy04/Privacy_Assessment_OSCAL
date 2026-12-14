> HISTORICAL / ĐÃ NGỪNG: Quy trình gán nhãn PIA mới đã được thay bằng case study có bằng chứng. Không chạy các lệnh trong tài liệu này. Xem [phạm vi hiện tại](../../research_scope.md).

# Codebook PIA ứng viên v0.1

Trạng thái: chuẩn bị cho pilot độc lập, chưa chốt bằng agreement người đánh giá. Không có người tham gia hoặc nhãn chuyên gia nào được tạo thay dữ liệu thật.

Hướng dẫn thao tác và bộ 20 pilot/257 main: [walkthrough](independent_annotation_walkthrough.md). Ưu tiên bộ guided để đọc được text/context và báo agreement main riêng; lệnh không có review plan bên dưới chỉ dành cho quy trình all-unit cũ, không dùng để gộp pilot đã thảo luận vào điểm main.

Hai người làm riêng với snapshot và worksheet riêng, chưa xem output classifier/candidate mappings. Triage mỗi đơn vị: có nội dung xử lý dữ liệu được nguồn hỗ trợ (`yes`), không phù hợp (`no`), hoặc thiếu ngữ cảnh (`unknown`). Kiểm tra locator, thời điểm, ownership/cấu hình và điều kiện. Heading, boilerplate, mẩu câu thiếu chủ thể không mặc nhiên là bằng chứng.

`reviewer_id`, `rationale`, `codebook_version`, `locator_checked` do người thật điền. Hai worksheet trống chỉ là workpack. Mã kiểm tra metadata/consistency; không xác thực được danh tính và sự độc lập thực tế.

## Priority review

- `1`: đủ bằng chứng chỉ ra vấn đề cần xem xét theo rubric, như phạm vi người nhận/mục đích chưa rõ hoặc quản trị vượt kỳ vọng chưa có thông báo tương ứng. Ghi bằng chứng và điều chưa xác minh; vendor mô tả chia sẻ không tự động thành 1.
- `0`: đủ thông tin xét rubric mà không thấy tiêu chí ưu tiên trong phạm vi bằng chứng. Không đồng nghĩa an toàn.
- `unknown`: thiếu ngữ cảnh, mâu thuẫn nguồn hoặc cấu hình chưa rõ. Không đổi thành 0. `source_supported = no/unknown` phải triage/phân xử trước khi tạo benchmark.

## Threat/control/traceability

Dùng các loại [LINDDUN](https://linddun.org/) hiện liệt kê: Linking, Identifying, Non-repudiation, Detecting, Data Disclosure, Unawareness, Non-compliance. Ghi điều kiện; phân biệt threat có thể xảy ra với sự kiện quan sát. Non-compliance cần căn cứ nghĩa vụ và không đáp ứng.

Xét từng control: ID tồn tại, nội dung liên quan, điều kiện áp dụng, bằng chứng triển khai, bằng chứng hiệu lực. Thiếu hai bước cuối thì residual risk unknown. Guidance cần phù hợp quyền worker/admin; chưa chấm dễ hiểu/hữu ích thì không gọi usability đạt.

Coverage cần reference set độc lập và denominator rõ. Threat precision/recall so với nhãn phân xử cùng hồ sơ. Control precision là tỷ lệ đề xuất được chấp nhận; recall chỉ dùng khi reference đủ đầy và điều kiện tương đương. Traceability correctness cần người đối chiếu từng cạnh; hash/locator đúng chỉ là structural integrity.

## Agreement và phân xử

```powershell
.venv/Scripts/python.exe scripts/dt102.py evaluate-pia-reviews --collection data/processed/pia-20261214-v2 --reviewer-a data/processed/pia-review-v1/reviewer-a.csv --reviewer-b data/processed/pia-review-v1/reviewer-b.csv --output results/pia-priority-agreement-v1.json
```

Lệnh hiện từ chối worksheet trống. Khi có nhãn thật, yêu cầu hai reviewer khác ID, cùng codebook/tập bằng chứng. Tính priority agreement/kappa trên phần cả hai chấm được; báo unknown/ID bất đồng. Chưa đánh giá agreement threat/control hoặc adjudication; kappa không xác định thì null. Giữ nhãn gốc, phân xử và lưu rationale; không sửa theo model test errors.

Usability cần tác vụ trên hồ sơ thật, đồng thuận phù hợp, task completion, lỗi hiểu, thời gian tác vụ và phản hồi người dùng. Chưa tuyển mẫu thì chỉ có protocol; runtime máy không thay thời gian con người.
