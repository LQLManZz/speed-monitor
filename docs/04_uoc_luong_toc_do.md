# Giai đoạn 4 – Hiệu chỉnh pixel→mét & ước lượng tốc độ

**Trạng thái:** ⬜ chưa bắt đầu · **Phụ thuộc:** GĐ 3 + file `data/metadata/calibration/*.json` đã điền
Cập nhật lần cuối: 2026-11-26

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

## Kết quả theo video

| Video | Có calibration | Số xe đo | Sai số TB (km/h) | Ghi chú |
|---|---|---|---|---|
| | | | | |

## Quyết định

| Ngày | Quyết định | Lý do |
|---|---|---|
| | | |
