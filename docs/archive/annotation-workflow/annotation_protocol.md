> HISTORICAL / ĐÃ NGỪNG: Quy trình gán nhãn PIA mới đã được thay bằng case study có bằng chứng. Không chạy các lệnh trong tài liệu này. Xem [phạm vi hiện tại](../../research_scope.md).

# Protocol gán nhãn pilot

## Đơn vị và loại dữ liệu

Đơn vị là tình huống xử lý dữ liệu được mô tả bằng văn bản kèm ngữ cảnh quan sát được. Lưu nguồn/locator và phân biệt trích dẫn từ nguồn thực với vignette do nhóm dựng. `synthetic: true` dùng cho dữ liệu tạo giả lập; runner hiện chỉ chấp nhận loại này ở smoke. Nếu chọn nghiên cứu trên vignette do người tạo và chấm độc lập, cần sửa protocol/guard bằng một quyết định có ghi nhận trước; không đổi cờ thành false để lách kiểm tra.

## Rubric ứng viên trước pilot

- `priority_review = 1`: thông tin nguồn đủ để chỉ ra vấn đề có căn cứ cần ưu tiên rà soát, ví dụ xử lý/tiết lộ ngoài người nhận hoặc mục đích dự kiến, hạn chế quyền can thiệp có tác động rõ, hoặc thiếu thông tin thiết yếu về xử lý nhạy cảm.
- `priority_review = 0`: nguồn đủ chi tiết để đánh giá; không đạt tiêu chí ưu tiên đã định trong codebook. Không tương đương an toàn tuyệt đối.
- `priority_review = null`: chưa đủ thông tin hoặc chưa phân xử. Không đưa vào supervised training/evaluation; phân tích riêng tỷ lệ unknown.

Đây là rubric ứng viên cần thử bằng pilot, không phải nhãn pháp lý hay ground truth về tổn hại. Không dùng output rules để quyết định nhãn.

## Quy trình

1. Chọn pilot 60–100 tình huống độc lập, bao phủ ba miền, cả trường hợp ít vấn đề và thiếu thông tin.
2. Hai người gán nhãn độc lập, chưa xem output mô hình; ghi nhãn ưu tiên, threat labels, evidence, rationale, confidence và thông tin còn thiếu.
3. Dùng `annotation_sheet.csv` làm mẫu riêng cho từng người; giữ bản gốc. Có thể dùng bảng tính, không cần ứng dụng.
4. Tính Cohen's kappa cho nhãn nhị phân trên phần cả hai chấm được; báo số mẫu, tỷ lệ agreement và từng loại bất đồng. Đa nhãn tính riêng theo threat; không chỉ báo kappa trung bình.
5. Thảo luận/phân xử với người thứ ba nếu có; ghi người, lý do và codebook version. `adjudicated` chỉ được dùng sau bước này.
6. Chốt rubric trước tập đánh giá chính. Nếu sửa rubric vì pilot, ghi version và gán lại phần bị ảnh hưởng; không sửa nhãn theo lỗi mô hình trên test.

Mỗi record nghiên cứu cần `annotation_provenance` gồm `annotator_ids` (ít nhất hai ID khác nhau), `adjudicator_id`, `codebook_version`, `independent_labels_ref` (file/vị trí nhãn gốc độc lập), và `adjudication_ref` (file/vị trí quyết định phân xử). Guard chỉ kiểm tra metadata có đủ; không xác thực rằng con người đã thực hiện quy trình. Các file tham chiếu phải được giữ và kiểm tra thủ công khi đánh giá dataset.

## Ngữ cảnh được phép vào mô hình

Thông báo/ghi hình, người nhận và quyền chia sẻ, loại dữ liệu, thời hạn lưu và chính sách, cộng tác viên ngoài, ứng dụng không quản lý, telemetry, quyền tự chủ, công bố mục đích và khả năng xóa. Chỉ ghi điều có căn cứ. Thiếu dữ kiện là null; nhãn chuyên gia, controls tham chiếu và nhận định rủi ro không là input.

## Mapping và usability

Mapping legacy là `unreviewed`. Người rà soát độc lập phải xét control có giải quyết tình huống không, điều kiện áp dụng và bằng chứng triển khai. Không tính control coverage hợp lệ bằng kiểm tra ID tồn tại. Usability cần tác vụ và người tham gia thật, đồng thuận phù hợp; không lấy thời gian máy chạy làm usability.
