# Giai đoạn 4 – Hiệu chỉnh pixel→mét & ước lượng tốc độ

**Trạng thái:** ⬜ chưa bắt đầu (GĐ 3 đã xong) · **Phụ thuộc:** GĐ 3 ✅ + hệ số camera (góc cúi / HFOV / k của speed-monitor) hoặc file `data/metadata/calibration/*.json` đã điền
Cập nhật lần cuối: 2026-12-01

## Mục tiêu (chốt khi bắt đầu)
- Sai số tốc độ trung bình ≤ … km/h so với tham chiếu
- Chỉ áp dụng cho video `usable_for_speed = True` (camera đứng yên)

## Checklist
- [ ] Chọn nguồn tham chiếu tốc độ (GPS / súng bắn tốc độ / khoảng cách vạch kẻ + thời gian)
- [ ] Điền 4 điểm ảnh ↔ 4 điểm mét cho từng video cần đo
- [ ] Kiểm tra homography: chiếu lại vạch kẻ đã biết, sai số khoảng cách ≤ …
- [ ] Tính tốc độ từ quỹ đạo track (làm mượt, bỏ track quá ngắn)
- [ ] So sánh với tham chiếu, ghi sai số theo video
- [ ] Đạt mốc **M4**

## Ghép với thuật toán tốc độ có sẵn (`references/speed-monitor`)

Speed-monitor (YOLOv8 + ByteTrack, mô hình mặt đường từ góc cúi / HFOV / bề rộng xe, Theil-Sen trong vùng đo) có sẵn phần tính tốc độ. Khi ghép cần lưu ý (ghi lại 2026-12-01, lúc chốt GĐ 3):

- [ ] Thay `processor.py` (YOLOv8, ByteTrack, conf 0.15, `agnostic_nms`, ảnh 960) bằng `model/yolo26s_1280.pt` @1280 + cấu hình trong `data/tracking/tracker_chon.yaml` + `locBoxLongNhau` trước tracker (YOLO26 không có NMS nên `agnostic_nms` không còn tác dụng)
- [ ] `ghepTrack` hiện chạy sau khi có cả video; speed-monitor chốt tốc độ ngay khi xe rời vùng đo và bỏ mẫu cũ nếu mất dấu > 1 s (`MAX_GAP_S`). Chọn: chạy offline (đọc tracks CSV đã ghép) cho đánh giá sai số, hoặc ghép online với trễ ≤ 2 s cho demo
- [ ] **Tên lớp khác nhau:** model mình là `motorcycle`, speed-monitor tra bề rộng xe theo `motorbike` (0.71 m) → phải đổi tên, nếu không xe máy không góp vào tự tính độ cao H; `bicycle` chưa có bề rộng
- [ ] Vùng đo: thay băng ngang 8–40% bằng **đa giác mặt đường** cho từng video → bỏ được box ma trên vỉa hè (xe đỗ, người đi bộ bị nhận là xe máy)
- [ ] Không tính bản ghi "dung" (< 2 km/h) và người đi bộ (< ~5 km/h) vào tốc độ dòng xe
- [ ] Video 1080p: speed-monitor thu nhỏ về 960 trước khi xử lý → kiểm tra lại các hệ số pixel nếu đổi kích thước

## Kết quả theo video

| Video | Có calibration | Số xe đo | Sai số TB (km/h) | Ghi chú |
|---|---|---|---|---|
| | | | | |

## Quyết định

| Ngày | Quyết định | Lý do |
|---|---|---|
| | | |
