> Cập nhật phạm vi: dùng nhãn native công khai và PIA case study có bằng chứng; không gán nhãn PIA mới. Xem [scope hiện hành](research_scope.md). Những kế hoạch gán nhãn/nhân lực bên dưới là lịch sử, không còn là workflow hiện tại.

# Rà soát nguồn dữ liệu thật — 14/12/2026

**Cập nhật sau audit:** đã hoàn tất tải/import OPP-115 và MAPP EN, chạy native group CV. Các trạng thái “chưa nhập/chưa tải xong” dưới đây mô tả thời điểm lập kế hoạch; xem [kết quả thực thi](native_policy_results.md) và [manifest source](../reports/real-policies-v1/source_manifest.json) cho trạng thái mới. PolicyIE/PI-Extract/PrivacySpy không tham gia training run.

## Phạm vi kiểm tra

Rà soát dự án, tìm nguồn chính thức, đọc điều kiện và kiểm tra một số bản tải thực tế. Không huấn luyện trong lượt này; không dùng fixture hoặc tình huống trợ lý tạo làm dữ liệu nghiên cứu. Các bản tải thô lưu local tại `data/raw/external/2026-12-14/`, được ignore khỏi Git. Manifest có SHA256 tại `docs/implementation/real-data-audit-2026-12-14.json`.

## Kết luận kiểm chứng quan trọng

1. [Bài gốc, Data Availability](https://academic.oup.com/cybersecurity/article/11/1/tyaf010/8120331?searchresult=1) ghi dữ liệu không chia sẻ công khai vì lý do ethics/privacy. Không còn chỉ là “chưa tìm thấy raw data”. Full page có lúc bị công cụ chặn; thông báo Data Availability hiện đọc được trong kết quả tìm kiếm của nhà xuất bản. Không tái dựng participant records từ bảng tổng hợp.
2. Đã tải/kiểm tra ZIP MAPP 2.293.746 byte, CRC không lỗi; 64 EN + 91 DE sanitized policies và 155 CSV annotation. Không đếm 640 ZIP entries thành mẫu: có directory và `__MACOSX`.
3. MAPP EN có 3.976 cặp policy–segment có annotation, DE có 6.871. Trong trường category có `[]`, `First Party`, `Third Party`, và cả hai. Đây không phải nhãn nguy cơ. EN: 2.409 `[]`, 1.023 First Party, 179 cả hai, 365 Third Party. Phải đọc annotation scheme/manual và kiểm tra coverage trước khi diễn giải `[]` thành âm tính.
4. Đã tải PrivacySpy index, rubric và products: 269 hồ sơ, 12 chiều rubric. `lastUpdated` trong products khác key `last_updated` ở index. Parse được 269 ngày, phạm vi 23/06/2020–11/01/2025. Zoom 26/05/2021; Dropbox 28/03/2021; Microsoft 24/06/2020. Không dùng các rating này làm nhãn của policy 2026.
5. Đã tìm được PIA thật từ FTC/DOL và hướng dẫn PIA UBC, sát meeting/cloud/MDM hơn corpus web tổng quát. Chúng là nguồn kiểm chứng tài liệu, không tự động là ground truth đầy đủ hoặc bằng chứng controls triển khai hiệu quả.

## Bảng nguồn và quyết định

| Nguồn chính thức | Dữ liệu/nhãn thực | Khả năng dùng, điều khoản và cập nhật | Quyết định |
|---|---|---|---|
| [MAPP — Usable Privacy](https://www.usableprivacy.org/data/) | 155 policy, 64 EN/91 DE, annotation của người được đào tạo luật; đã kiểm tra local | Corpus LREC 2022/v1.0, không xác nhận cập nhật liên tục. Readme giới hạn nghiên cứu/giảng dạy/học thuật theo tinh thần attribution-noncommercial; giữ thông báo và trích bài | **Nguồn khởi động chắc chắn hiện có.** Dùng EN và nhãn gốc; DE chỉ dùng khi có năng lực/ngôn ngữ mô hình phù hợp, không dịch để tạo test mới |
| [OPP-115 — Usable Privacy](https://www.usableprivacy.org/data/) | 115 website policies, nhãn thực hành dữ liệu từ ba người học luật | Trang chính thức còn link v1.0 94,5 MB; lượt tải đầy đủ chưa hoàn tất, không có checksum local. Điều khoản research/noncommercial như nguồn, không tự đổi thành một phiên bản CC chuẩn cụ thể | **Ưu tiên tải kế tiếp**, dùng multi-label native taxonomy. Không coi đã có trong dự án |
| [PolicyIE — ACL 2021](https://github.com/wasiahmad/PolicyIE) | 31 policies, 5.250 intent/11.788 slot annotations theo bài; link sanitized_split.zip trong repo | Repo code MIT; xác minh quyền dữ liệu/underlying policies trước tái phân phối. Link archive đã kiểm chứng, tải đầy đủ chưa hoàn tất. Không chạy prepare.sh bên thứ ba trong lượt audit | Nguồn bổ trợ extraction khi importer, provenance và điều khoản đã kiểm tra |
| [PI-Extract](https://github.com/um-rtcl/piextract_dataset) | CoNLL/BIO: COLLECT, SHARE, NOT_COLLECT, NOT_SHARE, annotation guidelines | Repo công khai; không thấy LICENSE cấp repo ở root khi duyệt, cần kiểm tra quyền trước đóng gói. Không nhầm với dự án piisa/pii-extract khác lĩnh vực | Tham khảo taxonomy/trích xuất; chưa làm nguồn bắt buộc. Kiểm tra overlap OPP trước transfer |
| [PrivacyGLUE](https://github.com/infsys-lab/privacy-glue), [PLUE](https://github.com/JFChi/PLUE) | Benchmark/preprocessing cho OPP/MAPP-related/PolicyIE/APP-350/QA, tùy benchmark | Không phải dataset độc lập mới. Code GPL-3.0 hoặc MIT không thay giấy phép corpus gốc | Dùng protocol và baseline cùng task; không cộng số corpus thành dữ liệu độc lập |
| [PrivacySpy API](https://privacyspy.org/api/), [terms](https://privacyspy.org/terms-and-privacy/) | 269 hồ sơ có rubric, nguồn dẫn, nhãn community; đã tải | Nội dung PrivacySpy theo CC BY, ngoại lệ nội dung từ nguồn khác. Dữ liệu có thể sai/cũ; nhận xét không phải kết luận pháp lý. Có parent/children để kiểm soát leakage | **Nguồn evidence/temporal audit phụ**, không dùng score làm nhãn harm. Loại contributor/contact fields khỏi modelling và bản dẫn xuất |
| [PrivaSeer](https://privaseer.ist.psu.edu/data) | 3.967.487 privacy policies theo nguồn | CC BY-NC-SA cho nghiên cứu/giảng dạy; corpus lớn, không có sẵn nhãn PIA DT102 | Chưa tải vì không cần quy mô này; không pretrain từ đầu cho môn học |
| [Princeton–Leuven](https://privacypolicies.cs.princeton.edu/) | Hơn 1 triệu snapshots, hơn 100.000 website theo nguồn | Nguồn lịch sử; cần xác minh license/archive/date nếu dùng. Trang full có lúc không truy cập qua công cụ | Dự phòng temporal shift; không chọn làm điều kiện bắt buộc |
| [FTC M365 PIA, February 2025](https://www.ftc.gov/system/files/ftc_gov/pdf/February-2025-M365-PIA.pdf) | PIA 11 trang, nêu Teams, OneDrive, SharePoint, dữ liệu/chia sẻ/lưu giữ/risk evaluation | Tài liệu tổ chức thật, phiên bản lịch sử; giữ context cơ quan, trang/mục. Không mở rộng nhận định cho mọi cấu hình M365 | **Case study cốt lõi** cho meeting + cloud và truy vết |
| [DOL Cloud Services PIA](https://www.dol.gov/agencies/oasam/centers-offices/ocio/privacy/oasam/dolcs) | PIA thật về Teams, OneDrive/SharePoint, Intune/MDM, data flows | Trang đã đọc; cần lưu version/ngày truy cập và review rights trước phân phối toàn văn | **Case study cốt lõi** có chuỗi meeting/cloud/thiết bị |
| [UBC PIA guidelines, August 2020](https://privacymatters.ubc.ca/sites/default/files/PIA%20Guidelines%20for%20Video%20Collaboration%200820.pdf) | Hướng dẫn 2 trang về video collaboration, notice và mục đích sử dụng | Hướng dẫn lịch sử, không phải benchmark nhãn hay policy hiện hành. Quyền nội dung của trường phải được giữ | Nguồn kiểm chứng điều kiện và user guidance |
| [FTC Zoom case](https://www.ftc.gov/legal-library/browse/cases-proceedings/192-3167-zoom-video-communications-inc-matter) | Complaint/order công khai về dịch vụ meeting/cloud | Phân biệt allegations/settlement/order; không suy ra mọi mô tả là một nhãn vi phạm đã xét xử | Chỉ làm case giữ ngoài train; không dùng toàn case dương để tính specificity/accuracy |
| [Retina-X case](https://www.ftc.gov/legal-library/browse/cases-proceedings/172-3118-retina-x-studios-llc-matter) | Hồ sơ monitoring apps thật | Không mặc định stalkerware = BYOD workplace; phải có evidence phù hợp phạm vi | Dự phòng, loại nếu thiếu ngữ cảnh nghề nghiệp |
| [BC public PIA package](https://docs.openinfo.gov.bc.ca/Response_Package_CTZ-2022-22614.pdf) | Search index nêu PIA Teams và Intune | Full PDF chưa mở được trong lượt này; có thể có redaction. Chưa tính vào dữ liệu khả dụng/đã đọc | Chỉ registry chờ xác minh |

## Nguồn hiện hành cho tập DT102 mới

| Nguồn | Tính xác thực và thời điểm | Cách dùng |
|---|---|---|
| [Zoom privacy statement](https://www.zoom.com/en/trust/privacy/privacy-statement/) | Trang chính thức ghi last updated 07/12/2026; đã đọc | Thu thập phiên bản, đoạn/chương về dữ liệu và chia sẻ, không dùng rating Zoom năm 2021 làm nhãn |
| [Zoom retention standard](https://support.zoom.com/hc/en/article?id=zm_kb&sysparm_article=KB0074786) | Official support, phụ thuộc account settings và ngoại lệ | Bằng chứng điều kiện retention, không tự điền retention_days=90 |
| [Intune personal data](https://learn.microsoft.com/en-us/intune/privacy/) và [device visibility](https://learn.microsoft.com/en-us/intune/intune-service/user-help/what-info-can-your-company-see-when-you-enroll-your-device-in-intune) | Tài liệu BYOD/MDM chính thức; một số trang có thông báo authorization nhưng nội dung cơ bản đọc được | Lưu đoạn và điều kiện enrollment, không suy diễn có log thiết bị thật |
| [Dropbox privacy](https://www.dropbox.com/en/privacy) | Hiện effective 30/05/2025; trang thông báo bản mới effective 01/01/2027 | Tách published/effective/retrieved_at; không dùng bản tương lai làm policy hiện hành ngày 14/12/2026 |
| [OneDrive overview](https://learn.microsoft.com/en-us/sharepoint/onedrive-privacy-security-overview) | Tài liệu chính thức | Bổ sung data handling; không xem mô tả vendor là bằng chứng triển khai ở cơ quan cụ thể |

## Những nguồn loại khỏi thực nghiệm chính

- 120 fixture giả lập và 9 pilot candidates do trợ lý tạo; chỉ giữ trong khu vực test/lịch sử nếu cần, tuyệt đối không gắn `synthetic=false`.
- Log meeting, Drive permission hoặc BYOD telemetry chưa từng thu thập. Không gọi dữ liệu mô tả là runtime telemetry.
- Phản hồi khảo sát riêng tư của paper gốc, dữ liệu cá nhân lộ lọt, transcript cuộc họp hoặc scrape tài khoản không được phép.
- Nguồn tin/news/social chỉ làm đầu mối tìm hồ sơ chính thức, không tự làm ground truth.

## Hạn chế còn lại của audit

OPP/PolicyIE đã xác minh link nhưng chưa tải xong; full BC PIA chưa đọc; rights của PI-Extract chưa xác nhận. Không dùng trạng thái này để khẳng định các nguồn không tồn tại. Đã dừng lượt tải batch chậm để không để tiến trình nền chạy tiếp. Chưa chạy importer/huấn luyện, chưa có nhãn priority_review mới, chưa có kiểm định mô hình tốt hơn.
