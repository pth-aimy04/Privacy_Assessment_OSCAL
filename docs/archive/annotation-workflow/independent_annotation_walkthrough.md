> HISTORICAL / ĐÃ NGỪNG: Quy trình gán nhãn PIA mới đã được thay bằng case study có bằng chứng. Không chạy các lệnh trong tài liệu này. Xem [phạm vi hiện tại](../../research_scope.md).

# Hướng dẫn gán nhãn độc lập trên dữ liệu DT102 hiện tại

Bạn và một thành viên khác cùng đọc cùng bằng chứng nhưng chấm riêng. Không chia đôi dữ liệu cho mỗi người chấm một nửa. Thành viên nhóm có thể làm reviewer nếu được hướng dẫn cùng codebook; không tự gọi họ là chuyên gia. Người thứ ba phân xử là tốt nhất; nếu chỉ hai người, thảo luận đồng thuận và ghi đúng cách phân xử.

MAPP/OPP-115 đã có annotation xuất bản để chạy native benchmark, không cần gán lại 7.736 đoạn. Đợt này dành cho collection PIA mới: bốn tài liệu công khai, 286 đơn vị trích xuất, 277 text groups. Chưa có nhãn người thật. Hai agency sources chưa tải được không nằm trong phần gán nhãn này.

## 1. Mở đúng bộ hồ sơ

Thư mục local: `data/processed/pia-review-guided-v1/`.

- `reviewer-a-pilot.csv`, `reviewer-b-pilot.csv`: cùng 20 đơn vị chấm thử, lấy 5 đơn vị từ mỗi nguồn theo seed42.
- `reviewer-a-main.csv`, `reviewer-b-main.csv`: cùng 257 đơn vị chấm chính thức.
- `review_plan.json`: ID pilot/main được chọn trước khi có nhãn. Không sửa danh sách sau khi thấy kết quả.
- `adjudication-blank.csv`: mẫu lưu quyết định cuối, hiện trống.
- `evidence-reader.md`: bản đọc văn bản và ngữ cảnh, không có nhãn gợi ý.

Mỗi CSV đã kèm text, heading, đoạn trước/sau, URL và locator. Mở bằng Excel qua Data → From Text/CSV, chọn UTF-8, bật Wrap Text. Khi lưu giữ định dạng CSV UTF-8 và nguyên tên cột. Sao chép file để làm việc, giữ bản trống dự phòng. Toàn văn trong bộ local không được đẩy lên Git công khai.

Đọc [codebook ứng viên](pia_review_codebook.md). Chưa xem `configs/pia_candidate_proposals.json`, candidate chains hoặc dự đoán mô hình khi gán nhãn ban đầu; chúng có thể làm hai người cùng bị dẫn dắt.

## 2. Hiểu phần được nhập và phần giữ nguyên

| Cột nhập | Cách điền |
|---|---|
| reviewer_id | Mã người thật: cùng một người dùng `R01` ở mọi dòng của file A, người còn lại dùng `R02` ở file B. |
| source_supported | `yes`: đoạn và ngữ cảnh hỗ trợ một assertion xử lý dữ liệu có nghĩa; `no`: chỉ mục lục/heading/boilerplate hoặc ngoài phạm vi; `unknown`: chưa đủ ngữ cảnh để phân định. Không phải xác nhận vendor nói đúng ngoài thực tế. |
| priority_review | `1`, `0`, hoặc `unknown`, theo rubric bên dưới. Nếu source_supported là no/unknown thì bắt buộc unknown. |
| threat_labels | JSON array tên threat, ví dụ `[]`; dùng `unknown` khi chưa đủ điều kiện đánh giá. Mỗi threat cần lý do/điều kiện trong rationale. |
| control_ids | JSON array ID OSCAL nếu đã đọc và đánh giá relevance; dùng `unknown` khi chưa đánh giá. Không suy từ từ khóa hoặc chỉ từ ID tồn tại. |
| locator_checked | `yes` sau khi thực sự tìm và đối chiếu đoạn trong nguồn/snapshot. Chưa tìm được thì để trống, báo người chuẩn bị dữ liệu xử lý; không điền yes để vượt kiểm tra. |
| rationale | Giải thích bằng chứng, actor, loại dữ liệu, recipient, điều kiện, lý do nhãn và thông tin thiếu. Không chỉ ghi “đồng ý”. |
| codebook_version | Pilot dùng `v0.1`; main dùng cùng phiên bản đã chốt sau pilot, ví dụ `v1.0`. Chỉ ghi v1.0 sau khi nhóm thực sự chốt và lưu codebook. |

Giữ nguyên evidence_id, text_sha256 và mọi cột văn bản/ngữ cảnh/nguồn/phase. Không dịch đè lên text, tự thêm tình huống, chỉnh câu gốc hoặc suy cấu hình triển khai không được nguồn nói tới. Ghi bản dịch/ghi chú vào file riêng nếu cần.

`[]` nghĩa là đã xét mà chưa xác định nhãn phù hợp trong phạm vi bằng chứng; `unknown` nghĩa là chưa đủ điều kiện xét. Không dùng hai giá trị thay nhau. CLI hiện chỉ tính agreement của priority; chưa parse hoặc đánh giá threat/control arrays.

## 3. Quyết định priority như thế nào

Đây là nhãn “cần ưu tiên rà soát PIA”, không phải nhãn vi phạm hoặc xác suất tổn hại.

1. Xác định đoạn đang nói về ai, dữ liệu gì, ai nhận/truy cập, để làm gì, điều kiện nào. Đọc heading và surrounding context, đối chiếu snapshot đúng phiên bản.
2. Nếu chỉ là tiêu đề/liên kết điều hướng, đánh dấu source_supported=no và priority_review=unknown. Không coi là âm tính an toàn để cân bằng lớp.
3. Nếu đoạn có nội dung nhưng thiếu cấu hình/người nhận/mục đích cần thiết để quyết định, dùng unknown và ghi chính xác thiếu gì.
4. Dùng 1 khi đủ căn cứ theo rubric đã chốt để yêu cầu rà soát: nêu rõ sự không tương xứng/thiếu rõ ràng có hệ quả privacy và điều kiện áp dụng. Một câu mô tả thu thập hoặc chia sẻ dữ liệu tự nó không đủ để gán 1.
5. Dùng 0 khi đủ thông tin để xét rubric nhưng chưa thấy tiêu chí ưu tiên trong phạm vi đó. Không khẳng định toàn bộ dịch vụ an toàn.

Không ép đủ số nhãn 0/1; imbalance và unknown phải được báo đúng. Không dùng sentiment, vendor reputation hoặc score mô hình làm nhãn.

Không suy “policy thiếu thông báo/mục đích” chỉ vì một đoạn không nhắc đến chúng. Đọc phần liên quan của tài liệu và ghi phạm vi đã kiểm tra. Nếu vẫn không phân biệt được vấn đề đã có căn cứ với thiếu ngữ cảnh, dùng unknown. Hai người cần chốt quy tắc này ở pilot trước khi xem main.

## 4. Chấm thử 20 đơn vị

Hai người tự chấm file pilot của mình trước, không xem file nhau. Sau đó giữ nguyên hai bản nhãn ban đầu, xem các bất đồng và thống nhất định nghĩa/điều kiện. Lưu thay đổi vào một bản codebook mới rồi mới chấm main.

Ví dụ tập pilot đã chọn: `dropbox-privacy:0008` là heading; cần phân biệt nó với assertion. `intune-visibility:0009` là một list item ngắn, cần đọc heading phủ định và ngữ cảnh, không đọc riêng vài từ để suy admin có quyền xem dữ liệu. `zoom-privacy:0063` là thông tin có điều kiện archiving; không biến điều kiện thành cấu hình đang bật. Đây là bài tập đọc bằng chứng, không có đáp án priority được cung cấp sẵn.

Nếu một đoạn đã nằm trong pilot và đã thảo luận, không chuyển nó sang main. Bộ chia hiện tại giữ hai phần tách biệt. Pilot chỉ giúp chốt phương pháp, không gộp vào agreement chính thức của main.

## 5. Chấm chính thức 257 đơn vị

Mỗi người làm toàn bộ 257 dòng của file main riêng, theo cùng codebook đã chốt, không trao đổi đáp án. Có thể hỏi câu hỏi quy trình chung; nếu thay rubric sau khi main bắt đầu, phải ghi version/ảnh hưởng, không âm thầm sửa nhãn cho giống nhau.

Một rationale tốt cần trả lời: thông tin nào được nguồn nói rõ; điều kiện nào chưa biết; vì sao đủ/chưa đủ áp dụng tiêu chí ưu tiên; threat đề xuất dựa vào chi tiết nào. Threat theo [LINDDUN](https://linddun.org/threat-types/): Linking, Identifying, Non-repudiation, Detecting, Data Disclosure, Unawareness (nhóm Unawareness & Unintervenability), Non-compliance. Có luồng dữ liệu không tự chứng minh có threat; không suy Non-compliance khi chưa có căn cứ nghĩa vụ/không đáp ứng.

Nếu nhóm chưa đủ năng lực đánh giá controls, để unknown và thực hiện lượt chuyên gia riêng. Không điền danh sách ứng viên hiện có như gold labels. Nếu chỉ hoàn thành priority, chỉ được tuyên bố đã hoàn thành annotation/agreement priority.

## 6. Khóa nhãn và tính agreement trước phân xử

Lưu hai file main nguyên trạng, tính SHA256 bằng `Get-FileHash`, rồi chạy từ thư mục gốc dự án:

```powershell
.venv/Scripts/python.exe scripts/dt102.py evaluate-pia-reviews --collection data/processed/pia-20261214-v2 --reviewer-a data/processed/pia-review-guided-v1/reviewer-a-main.csv --reviewer-b data/processed/pia-review-guided-v1/reviewer-b-main.csv --review-plan data/processed/pia-review-guided-v1/review_plan.json --phase main --output results/pia-main-agreement-v1.json
```

Khi file còn trống lệnh sẽ từ chối; đó là hành vi đúng. Khi hoàn thành, kết quả báo 257 đơn vị, số cả hai có nhãn 0/1, số unknown ở ít nhất một người, raw agreement, Cohen's kappa và ID bất đồng priority. Kappa có thể null nếu không đủ biến thiên; không thay null bằng 1. Phải báo denominator và phân bố nhãn, không chỉ chọn kappa đẹp. Evaluator chưa tính agreement riêng source_supported, threat/control; cần đánh giá riêng trước khi kết luận về các nhãn đó.

Muốn tính pilot, đổi hai tên file sang `*-pilot.csv`, `--phase pilot` và dùng output mới. Không ghi đè kết quả. Không tính agreement sau khi hai người sửa nhãn theo đồng thuận vì sẽ làm nó cao giả tạo.

## 7. Phân xử và review controls

Sau khi tính agreement, mở hai bộ nhãn và điền `adjudication-blank.csv`: nhãn cuối, người phân xử thật, lý do và hash hai file gốc. Giữ nhãn độc lập ở file gốc, không ghi đè. Có thể để unknown sau phân xử nếu nguồn vẫn thiếu. Nếu không có người thứ ba, ghi rõ phân xử đồng thuận giữa R01/R02.

Mỗi reference threat cần evidence/điều kiện. Sau khi khóa reference, người đánh giá mới xem sáu candidate chains của dự án và chấm riêng từng cạnh evidence→flow→threat→control→guidance: supported/unsupported/unknown, lý do và điều kiện. Với mỗi control phân biệt relevance, implementation evidence và effectiveness evidence. Thiếu bằng chứng triển khai/hiệu lực thì residual risk unknown.

Việc chấm sáu ứng viên chỉ đo chất lượng các đề xuất đó. Threat recall/coverage đòi reference đầy đủ được tạo độc lập; control recall không tính khi chưa có reference đủ đầy. Không coi người gán nhãn sinh viên thành chuyên gia hoặc coi câu trả lời AI là reviewer thứ hai.

## 8. Hồ sơ nộp và giới hạn

Giữ review_plan trước nhãn, codebook trước/sau pilot, hai file pilot gốc, hai file main gốc, kết quả agreement trước phân xử, adjudication và nhật ký thay đổi. Metadata danh tính dùng mã; bảng ánh xạ người thật giữ nội bộ. Chỉ đưa dữ liệu dẫn xuất được phép vào báo cáo/Git, không công khai nguyên văn vendor policy chỉ vì đã có CSV.

Hoàn thành phần này giúp có annotation/reference PIA và bằng chứng agreement. Nó chưa tự hoàn thành usability, xác minh control hoạt động hoặc biến bốn tài liệu thành benchmark tổng quát. Không gộp điểm priority/threat mới với F1 native MAPP/OPP như cùng một task.
