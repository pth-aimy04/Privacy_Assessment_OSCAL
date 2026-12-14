# Ma trận tài liệu – khoảng trống – thực nghiệm

Đây là tổng hợp có phạm vi, chưa phải systematic review toàn lĩnh vực. Đánh dấu đọc toàn văn hay chỉ abstract khi bổ sung từng nguồn; không dùng khoảng trống cũ như thể các bài mới chưa giải quyết.

| Tài liệu | Bằng chứng đọc/điểm liên quan | Hướng kiểm chứng trong DT102 |
|---|---|---|
| [DT102 v2](https://arxiv.org/html/2407.10094v2) | Đã đọc phương pháp/hạn chế: khảo sát và quyền tự chủ | Dữ liệu có ngữ cảnh, ablation autonomy; không tái dựng raw survey |
| [PIA/PRA systematic review 2024](https://doi.org/10.1109/ACCESS.2024.3360864) | Lượt đối chiếu truy cập abstract/snippet; PDF bị chặn. Điểm nêu: thiếu đánh giá nghiêm ngặt | Protocol đánh giá định trước; cần đọc toàn văn trước khi trích chi tiết |
| [Scoping review 2024](https://pure.strath.ac.uk/ws/portalfiles/portal/228502383/van-der-Schyff-etal-CS-2024-Privacy-policy-analysis.pdf) | Đọc toàn văn phần mở đầu/phương pháp/thảo luận liên quan; ambiguity, thiếu user evaluation và privacy theory | Rubric + evidence + usability có dữ liệu thật |
| [NLP survey 2025, preprint](https://arxiv.org/html/2501.10319v1) | Đọc mục corpus/challenges/context; bản có số đếm bài không thống nhất giữa abstract và conclusion, không dùng số đó làm kết quả nhóm | Nhãn chi tiết, ngữ cảnh và cross-domain |
| [PrivacyGLUE 2023](https://www.mdpi.com/2076-3417/13/6/3701) | Đọc tasks/limitations: tiếng Anh, thiếu expert baseline | Tái lập task phụ cùng nhãn; không coi benchmark NLP là PIA risk dataset |
| [GDPR taxonomy/corpus 2024, preprint](https://arxiv.org/html/2410.04754v1) | Đọc phần document-level split và cross-corpus evaluation | Chia theo document/provider/family thay vì random sentence |
| [LINDDUN knowledge 2025](https://www.sciencedirect.com/science/article/pii/S0167404825001087) | Abstract/preview; full-text chưa truy cập trong lượt đối chiếu | Kiểm tra cập nhật codebook trước khi chốt taxonomy, không tuyên bố giải quyết lại cùng khoảng trống |
| [Calibration, ICML 2017](https://proceedings.mlr.press/v70/guo17a) | Cơ sở kỹ thuật, không phải paper WFH | Kiểm tra xác suất riêng với F1; hiệu chuẩn không mặc định thành công |

## RQ và giả thuyết tiền đăng ký của nhóm

- RQ1/H1: văn bản + ngữ cảnh cải thiện macro-F1/PR-AUC so với chỉ văn bản trên cùng split theo nhóm? Primary comparison: text_context vs text; giả thuyết chưa được kiểm chứng.
- RQ2/H2: calibration cải thiện Brier/log loss và decision cost ở ngưỡng validation? So raw/calibrated trên cùng fitted model; không dùng điểm F1 làm bằng chứng calibration.
- RQ3: hiệu năng/ngưỡng ổn định thế nào theo seed, miền và nguồn mới? Pipeline hiện có seed và domain slices; leave-one-domain-out và external corpus chưa chạy.
- RQ4: evidence–threat–control có phù hợp và dễ sử dụng? Cần nhãn mapping độc lập và usability study; thiếu dữ liệu phải để chưa đánh giá.

## Danh mục khoảng trống ứng viên

Ngữ cảnh quốc gia/nghề nghiệp/nền tảng; chuỗi meeting–BYOD–cloud; thiếu corpus đúng nhiệm vụ; nhãn chi tiết; bất đồng gán nhãn; dữ liệu cũ; trùng/paraphrase/bản dịch; document/provider leakage; minority-class performance; cross-domain; calibration; ngưỡng gắn chi phí; tính khả thi và quyền tự chủ; control applicability vs ID coverage; residual-risk evidence; explanation faithfulness; domain/demographic fairness; seed/split/wording stability; usability; computational/annotation cost. Chỉ ba trọng tâm đã chốt là dữ liệu đúng nhiệm vụ, ngữ cảnh + quyết định được hiệu chuẩn, và truy vết có căn cứ. Đây không phải tuyên bố các khoảng trống đều chưa có ai giải quyết.
