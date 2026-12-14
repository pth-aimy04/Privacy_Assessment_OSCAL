# Đối chứng dung lượng đặc trưng và audit bổ sung

V1 so segment tối đa 12.000 đặc trưng với context hai nhánh, mỗi nhánh 12.000. Vòng `real-policies-capacity-20261214-v1` bổ sung segment_wide với trần 24.000, cùng C grid, group splits, calibration, FN:FP=5:1 và seeds 42/43/44. Có 30 bundles mới; tổng hai vòng 120 bundles thực, không phải 120 mẫu population độc lập.

Config được lưu trước 30 bundles. Thiết kế sau khi xem v1 nên là **exploratory**, chưa xác nhận trên test mới. Không đổi model/ngưỡng/nhãn/split v1. Maximum budget tương đương chưa đảm bảo learned dimensions/semantic capacity bằng nhau. Vòng mới ghi actual feature count; không sửa lock v1 để bổ sung sau test.

```powershell
.venv/Scripts/python.exe scripts/dt102.py run-policies --prepared data/processed/policies-v1 --config configs/policy_capacity_followup.yaml --output results/real-policies-capacity-NEW
.venv/Scripts/python.exe scripts/dt102.py audit-policy-followup --reference results/real-policies-20261214-v1 --followup results/real-policies-capacity-20261214-v1 --output results/real-policies-capacity-20261214-v1/followup-audit-NEW.json
```

Audit từ chối records/splits/config lệch, artifact/lock thay đổi, prediction không dùng r* đã khóa hoặc OOF lặp. Tính metrics mỗi nhãn/mode/seed, native macro/micro, primary paired group-bootstrap CI, source slices và sensitivity FN thuộc {1,2,5,10}, FP=1. Sensitivity **giữ r* FN5:FP1 ban đầu**, không chọn lại trên test; chỉ stress test operating point.

Queue có 140 mục FP/FN: tối đa 10 ví dụ mỗi corpus/model/loại lỗi ở seed42, lấy mẫu seed cố định. Có source IDs/output thật; nguyên nhân để null chờ đọc. Nhận định trợ lý được lưu riêng là giả thuyết phân tích, không thành expert gold hoặc sửa nhãn gốc.

Seed42: native macro-F1 segment_wide 0,6218 (MAPP), 0,6880 (OPP). Primary effect segment_wide trừ context là -0,0052, CI [-0,0326; 0,0233] ở MAPP; +0,0243, CI [0,0083; 0,0409] ở OPP. CI exploratory, chưa điều chỉnh multiple comparisons, không refit. Không kết luận context thắng nhất quán hoặc vượt paper.

Source slices chưa là demographic fairness. Encoder/PrivBERT, validated taxonomy transfer và corporate-parent audit chưa làm. Survey WFH không có classifier cùng task để so F1. Chi phí là giả định; RSS sau fit chưa là peak RAM.
