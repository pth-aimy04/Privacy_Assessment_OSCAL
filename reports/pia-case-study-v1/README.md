# Case study PIA có bằng chứng

Phạm vi: video meeting, BYOD và cloud storage. Đây là phân tích mô tả các tuyên bố trong tài liệu công khai, không tạo nhãn huấn luyện hoặc dự đoán rủi ro.

Sáu case được chọn có chủ đích, hai case mỗi miền. Bốn tài liệu đã tải; ba tài liệu được dùng trong các chuỗi case. Hai nguồn agency chưa tải được không được thay bằng dữ liệu dựng. Không suy tỷ lệ sự cố hoặc mức an toàn của toàn bộ nhà cung cấp.

Kiểm tra được: byte snapshot, trích xuất lại, locator/text hash và control ID/title trong catalog OSCAL. Chưa đo: độ đúng mapping độc lập, threat/control recall, hiệu lực controls, residual risk và usability.

## Liên hệ với thực nghiệm native

MAPP/OPP-115 cung cấp nhãn gốc cho nhận diện category. Case study này là tuyến phân tích riêng: không chuyển category hoặc output mô hình thành threat/risk gold labels, không dùng case để tune mô hình hoặc ngưỡng.

## BYOD-01 — Thông tin thiết bị hiển thị cho quản trị viên

Nguồn: [Microsoft](https://learn.microsoft.com/en-us/intune/user-help/enrollment/data-visibility); main/article block 8; evidence `intune-visibility:0003`.

Source SHA256: `d27e227572d40250e9b5497a3cddd159c9d931c7094c5565843b5217084bb524`. Text SHA256: `2f99f9fd5998121de2e9f95c5fd9199e0f22d7500bd540bef61d568076d4febb`.

**Tuyên bố được tài liệu mô tả:** Tài liệu Intune mô tả một số thông tin thiết bị, gồm model và serial number, có thể hiển thị cho người quản trị hoặc hỗ trợ có quyền admin sau enrollment.

**Luồng phân tích và điều kiện:**

- Actor/recipient: Enrolled device → IT administrators/support with administrator access.
- Dữ liệu: Device model and serial number.
- Mục đích/phạm vi: Device administration, exact deployment purpose requires confirmation.
- Trust boundary: Personal device to organization administration.
- Điều kiện: Device enrolled in Intune; platform/configuration apply.

**Threat hypotheses — suy luận có điều kiện, chưa là ground truth:**

- Identifying: Cần xem xét khả năng liên kết thông tin thiết bị với người dùng nếu định danh được kết hợp; đoạn nguồn không chứng minh một sự cố tái định danh.

- Unawareness: Chỉ trở thành vấn đề thiếu nhận biết nếu thông báo enrollment không giải thích phạm vi truy cập; chưa có thông báo của một tổ chức cụ thể để kiểm chứng.

**Control tham chiếu — ID hợp lệ chưa chứng minh relevance hoặc hiệu lực:**

- AC-6 — Least Privilege: Tham chiếu để xem xét quyền tối thiểu đối với admin hoặc người xem thông tin. Cần thêm: Role assignments, quyền cần thiết cho tác vụ và kết quả rà soát quyền thực tế.

- PT-5 — Privacy Notice: Tham chiếu để xem xét thông báo privacy về dữ liệu, recipient và mục đích. Cần thêm: Nội dung thông báo đúng phiên bản, thời điểm hiển thị và đối tượng nhận thông báo.

**Thông tin chưa biết:**

- Ai thực sự có quyền quản trị trong tổ chức áp dụng?

- Thông báo enrollment giải thích những trường dữ liệu nào?

- Dữ liệu quản trị được lưu bao lâu?

**Hướng dẫn ứng viên:** Check enrollment notice and administrator access scope with IT; do not infer access to personal content. Chưa đánh giá với người dùng.

**Residual risk:** unknown; chưa có bằng chứng triển khai và hiệu lực giảm thiểu.

## BYOD-02 — Phạm vi inventory ứng dụng trên thiết bị cá nhân

Nguồn: [Microsoft](https://learn.microsoft.com/en-us/intune/user-help/enrollment/data-visibility); main/article block 41; evidence `intune-visibility:0032`.

Source SHA256: `d27e227572d40250e9b5497a3cddd159c9d931c7094c5565843b5217084bb524`. Text SHA256: `c695098c66e9a6f713de02536da58a1fb2a396aae54ea6949285f6e8f6cf977b`.

**Tuyên bố được tài liệu mô tả:** Tài liệu Intune mô tả khả năng thấy inventory ứng dụng được quản lý trên thiết bị cá nhân; một số cấu hình có thể cho phép phạm vi rộng hơn.

**Luồng phân tích và điều kiện:**

- Actor/recipient: Personal device application inventory → Organization administration.
- Dữ liệu: Managed application inventory; wider scope depends on configuration.
- Mục đích/phạm vi: Administration; deployment-specific purpose unknown.
- Trust boundary: Personal/work profile to organization.
- Điều kiện: Visibility depends on enrollment and platform configuration.

**Threat hypotheses — suy luận có điều kiện, chưa là ground truth:**

- Unawareness: Cần đối chiếu cấu hình enrollment và thông báo cho người dùng; chưa biết cấu hình triển khai cụ thể.

- Data Disclosure: Chỉ có căn cứ coi là phơi lộ quá mức khi phạm vi inventory vượt nhu cầu hoặc đối tượng được phép; tài liệu chưa chứng minh điều đó xảy ra.

**Control tham chiếu — ID hợp lệ chưa chứng minh relevance hoặc hiệu lực:**

- PT-3 — Personally Identifiable Information Processing Purposes: Tham chiếu để xem xét mục đích xử lý thông tin cá nhân. Cần thêm: Mục đích đã xác định, phạm vi dữ liệu và sự tương ứng với tác vụ tổ chức.

- PT-5 — Privacy Notice: Tham chiếu để xem xét thông báo privacy về dữ liệu, recipient và mục đích. Cần thêm: Nội dung thông báo đúng phiên bản, thời điểm hiển thị và đối tượng nhận thông báo.

- AC-6 — Least Privilege: Tham chiếu để xem xét quyền tối thiểu đối với admin hoặc người xem thông tin. Cần thêm: Role assignments, quyền cần thiết cho tác vụ và kết quả rà soát quyền thực tế.

**Thông tin chưa biết:**

- Platform/enrollment mode cụ thể là gì?

- Inventory có vượt ứng dụng công việc hay không?

- Người dùng có được giải thích khác biệt giữa các mode?

**Hướng dẫn ứng viên:** Ask IT for the actual enrollment mode and inventory scope before deciding how to separate personal/work use. Chưa đánh giá với người dùng.

**Residual risk:** unknown; chưa có bằng chứng triển khai và hiệu lực giảm thiểu.

## MEET-01 — Người nhận và khả năng lưu/chia sẻ nội dung cuộc họp

Nguồn: [Zoom](https://www.zoom.com/en/trust/privacy/privacy-statement/?cms_guid=false); main/article block 69; evidence `zoom-privacy:0067`.

Source SHA256: `bffab6c766c6f9d702ea9246a91f721d4e7f2fb9783ae941debbbade4d11a79e`. Text SHA256: `bb525b39258b567ba889fb3310d98dc8bc32075040914b62c4e1dcc483a675bc`.

**Tuyên bố được tài liệu mô tả:** Zoom mô tả khả năng hiển thị thông tin người tham gia và nội dung cho các actor cuộc họp; việc ghi, lưu và chia sẻ phụ thuộc phạm vi tính năng hoặc điều kiện được mô tả.

**Luồng phân tích và điều kiện:**

- Actor/recipient: Meeting participant → Hosts, participants and invitees.
- Dữ liệu: Participant identity and meeting content within the policy's conditional scope.
- Mục đích/phạm vi: Meeting participation and collaboration.
- Trust boundary: Participant environment to other meeting actors.
- Điều kiện: Specific visibility, recording and sharing depend on features/settings.

**Threat hypotheses — suy luận có điều kiện, chưa là ground truth:**

- Data Disclosure: Có thể cần xem xét phơi lộ nếu recipient hoặc việc lưu/chia sẻ vượt kỳ vọng và nhu cầu; không khẳng định mọi cuộc họp đều được ghi.

- Unawareness: Cần kiểm tra thông báo và quyền can thiệp trong cuộc họp thực tế; policy chung chưa chứng minh một người tham gia không được thông báo.

**Control tham chiếu — ID hợp lệ chưa chứng minh relevance hoặc hiệu lực:**

- AC-3 — Access Enforcement: Tham chiếu để xem xét thực thi quyền truy cập và phạm vi recipient. Cần thêm: Cấu hình quyền, danh sách đối tượng và bằng chứng kiểm tra truy cập trong hệ thống được phép.

- PT-5 — Privacy Notice: Tham chiếu để xem xét thông báo privacy về dữ liệu, recipient và mục đích. Cần thêm: Nội dung thông báo đúng phiên bản, thời điểm hiển thị và đối tượng nhận thông báo.

- PT-4 — Consent: Tham chiếu khi cơ chế đồng thuận phù hợp với bối cảnh; không mặc định consent là căn cứ duy nhất. Cần thêm: Cơ chế lựa chọn/đồng thuận thực tế và điều kiện áp dụng được tổ chức xác định.

**Thông tin chưa biết:**

- Ai là recipient trong cuộc họp đang đánh giá?

- Những tính năng ghi/lưu/chia sẻ nào được bật?

- Thông báo và thời hạn lưu được áp dụng như thế nào?

**Hướng dẫn ứng viên:** Confirm recipients, recording notice and sharing scope; avoid sensitive content when the scope is unclear. Chưa đánh giá với người dùng.

**Residual risk:** unknown; chưa có bằng chứng triển khai và hiệu lực giảm thiểu.

## MEET-02 — Luồng nội dung sang ứng dụng và integrations

Nguồn: [Zoom](https://www.zoom.com/en/trust/privacy/privacy-statement/?cms_guid=false); main/article block 77; evidence `zoom-privacy:0075`.

Source SHA256: `bffab6c766c6f9d702ea9246a91f721d4e7f2fb9783ae941debbbade4d11a79e`. Text SHA256: `24ea01b7c0843b342332a83898711e54d5f1633a1535b1fcd586e364861db86a`.

**Tuyên bố được tài liệu mô tả:** Zoom mô tả việc dữ liệu cá nhân và nội dung có thể được chia sẻ với ứng dụng/integrations theo settings và sự phê duyệt của account owner.

**Luồng phân tích và điều kiện:**

- Actor/recipient: Zoom account data/content → Approved applications and integrations.
- Dữ liệu: Personal data/content categories described by the policy.
- Mục đích/phạm vi: Integration functions; case-specific purpose unknown.
- Trust boundary: Meeting platform to integration provider.
- Điều kiện: Account settings and approved application scope.

**Threat hypotheses — suy luận có điều kiện, chưa là ground truth:**

- Data Disclosure: Cần xem xét quyền và phạm vi dữ liệu của từng integration; policy không chứng minh integration đang nhận dữ liệu tại một tổ chức cụ thể.

- Unawareness: Cần kiểm tra người dùng/khách đã được giải thích các integration và mục đích của chúng hay chưa.

**Control tham chiếu — ID hợp lệ chưa chứng minh relevance hoặc hiệu lực:**

- AC-3 — Access Enforcement: Tham chiếu để xem xét thực thi quyền truy cập và phạm vi recipient. Cần thêm: Cấu hình quyền, danh sách đối tượng và bằng chứng kiểm tra truy cập trong hệ thống được phép.

- PT-3 — Personally Identifiable Information Processing Purposes: Tham chiếu để xem xét mục đích xử lý thông tin cá nhân. Cần thêm: Mục đích đã xác định, phạm vi dữ liệu và sự tương ứng với tác vụ tổ chức.

- PT-5 — Privacy Notice: Tham chiếu để xem xét thông báo privacy về dữ liệu, recipient và mục đích. Cần thêm: Nội dung thông báo đúng phiên bản, thời điểm hiển thị và đối tượng nhận thông báo.

**Thông tin chưa biết:**

- Integration nào được phê duyệt và đang dùng?

- Từng integration nhận trường dữ liệu nào?

- Có cơ chế kiểm soát và thông báo khi quyền thay đổi không?

**Hướng dẫn ứng viên:** Review approved integrations and their permissions/policies with the account administrator. Chưa đánh giá với người dùng.

**Residual risk:** unknown; chưa có bằng chứng triển khai và hiệu lực giảm thiểu.

## CLOUD-01 — Nội dung và metadata đi vào dịch vụ lưu trữ

Nguồn: [Dropbox](https://www.dropbox.com/privacy); main/article block 11; evidence `dropbox-privacy:0011`.

Source SHA256: `4cfdeb19f694153b938d3d03956186ed99063e9d0266b1c35a9ba4520faedd70`. Text SHA256: `247355a221b04e3d9708217acc8f2f792ba77390ef1aafa994d228ba66cbfebb`.

**Tuyên bố được tài liệu mô tả:** Dropbox mô tả việc lưu, xử lý và truyền nội dung cùng thông tin liên quan để hỗ trợ lưu trữ và cộng tác.

**Luồng phân tích và điều kiện:**

- Actor/recipient: User files and related metadata → Dropbox service.
- Dữ liệu: Stored content and associated collaboration metadata.
- Mục đích/phạm vi: Storage, processing, transmission and collaboration.
- Trust boundary: User environment to cloud service.
- Điều kiện: Service use; enterprise agreement may modify policy terms.

**Threat hypotheses — suy luận có điều kiện, chưa là ground truth:**

- Data Disclosure: Cần xem xét quyền chia sẻ, chuyển dữ liệu và retention trong deployment cụ thể; việc dùng cloud tự nó không chứng minh phơi lộ quá mức.

- Unawareness: Cần kiểm tra người dùng hiểu phạm vi xử lý và thỏa thuận tổ chức áp dụng; chưa có dữ liệu về mức hiểu của người dùng.

**Control tham chiếu — ID hợp lệ chưa chứng minh relevance hoặc hiệu lực:**

- AC-3 — Access Enforcement: Tham chiếu để xem xét thực thi quyền truy cập và phạm vi recipient. Cần thêm: Cấu hình quyền, danh sách đối tượng và bằng chứng kiểm tra truy cập trong hệ thống được phép.

- SC-8 — Transmission Confidentiality and Integrity: Tham chiếu để xem xét bảo vệ tính bí mật/toàn vẹn khi truyền dữ liệu. Cần thêm: Cấu hình bảo vệ đường truyền và bằng chứng kiểm tra trên hệ thống được phép.

- SI-12 — Information Management and Retention: Tham chiếu để xem xét quản lý thông tin và thời hạn lưu. Cần thêm: Retention schedule, cấu hình xóa/lưu và bằng chứng thực thi tương ứng.

**Thông tin chưa biết:**

- Thỏa thuận tổ chức nào điều chỉnh phạm vi policy?

- Quyền chia sẻ, bảo vệ đường truyền và retention thực tế là gì?

- Những dữ liệu nhạy cảm nào được phép tải lên?

**Hướng dẫn ứng viên:** Check sharing permissions, retention and the applicable organization agreement before uploading sensitive files. Chưa đánh giá với người dùng.

**Residual risk:** unknown; chưa có bằng chứng triển khai và hiệu lực giảm thiểu.

## CLOUD-02 — Thông tin người xem và viewer analytics

Nguồn: [Dropbox](https://www.dropbox.com/privacy); main/article block 16; evidence `dropbox-privacy:0016`.

Source SHA256: `4cfdeb19f694153b938d3d03956186ed99063e9d0266b1c35a9ba4520faedd70`. Text SHA256: `72ed011ddf13997e1058569538a0823478fad25621d86580ba464f32874e7e28`.

**Tuyên bố được tài liệu mô tả:** Dropbox mô tả việc thu thập thông tin định danh, thiết bị và tương tác của người xem tại các phần dịch vụ có analytics cho chủ nội dung.

**Luồng phân tích và điều kiện:**

- Actor/recipient: Viewer interactions → Dropbox analytics processing; content owners where analytics is available.
- Dữ liệu: Viewer identity/device and interaction information.
- Mục đích/phạm vi: Viewer analytics in supported portions of the service.
- Trust boundary: Viewer activity to service/content owner.
- Điều kiện: Analytics-enabled content/features.

**Threat hypotheses — suy luận có điều kiện, chưa là ground truth:**

- Linking: Kết hợp định danh và hoạt động xem có thể liên kết hành vi; chưa biết trường dữ liệu và recipient thực tế trong một deployment.

- Unawareness: Cần kiểm tra thông báo cho người xem và khả năng can thiệp; policy không phải nghiên cứu về nhận thức của họ.

**Control tham chiếu — ID hợp lệ chưa chứng minh relevance hoặc hiệu lực:**

- PT-3 — Personally Identifiable Information Processing Purposes: Tham chiếu để xem xét mục đích xử lý thông tin cá nhân. Cần thêm: Mục đích đã xác định, phạm vi dữ liệu và sự tương ứng với tác vụ tổ chức.

- PT-5 — Privacy Notice: Tham chiếu để xem xét thông báo privacy về dữ liệu, recipient và mục đích. Cần thêm: Nội dung thông báo đúng phiên bản, thời điểm hiển thị và đối tượng nhận thông báo.

- AC-6 — Least Privilege: Tham chiếu để xem xét quyền tối thiểu đối với admin hoặc người xem thông tin. Cần thêm: Role assignments, quyền cần thiết cho tác vụ và kết quả rà soát quyền thực tế.

**Thông tin chưa biết:**

- Nội dung nào bật analytics và ai có quyền xem?

- Những trường thông tin nào được trình bày cho owner?

- Người xem được giải thích và có lựa chọn nào?

**Hướng dẫn ứng viên:** Review whether viewer analytics is enabled and what information the owner can access. Chưa đánh giá với người dùng.

**Residual risk:** unknown; chưa có bằng chứng triển khai và hiệu lực giảm thiểu.
