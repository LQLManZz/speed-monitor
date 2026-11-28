# Tiến độ tổng – Đo tốc độ phương tiện qua video

**Mục tiêu:** xác định tốc độ (km/h) từng phương tiện theo thời gian thực từ video/camera.
**Pipeline:** Object Detection → Multi-Object Tracking → hiệu chỉnh pixel→mét (homography) → tính tốc độ.
**Môi trường:** VS Code + extension Colab (GPU T4), dữ liệu qua Google Drive `MyDrive/Object-Detection-Vehicle-Trajectory`.

Cập nhật lần cuối: 2026-11-27

## Trạng thái các giai đoạn

Ký hiệu: ⬜ chưa bắt đầu · 🟨 đang làm · ✅ xong · ⛔ bị chặn

| # | Giai đoạn | Trạng thái | Tài liệu chi tiết | Ghi chú |
|---|---|---|---|---|
| 1 | Xử lý dữ liệu & chia tập | 🟨 | [01_xu_ly_du_lieu.md](01_xu_ly_du_lieu.md) | Đã chạy Colab đủ 17 video (2347 ảnh, 64 785 box tự động); chờ rà soát nhãn |
| 2 | Chọn & huấn luyện Object Detection | 🟨 | [02_object_detection.md](02_object_detection.md) | 2a xong: YOLO26x tốt nhất trên dữ liệu thật; train/val đã gán lại bằng yolo26x_sahi. 2b: notebook 03 fine-tune YOLO26s đã viết, chờ chạy Colab |
| 3 | Chọn thuật toán Multi-Object Tracking | ⬜ | [03_multi_object_tracking.md](03_multi_object_tracking.md) | Cần detector từ GĐ 2 |
| 4 | Hiệu chỉnh & ước lượng tốc độ | ⬜ | [04_uoc_luong_toc_do.md](04_uoc_luong_toc_do.md) | Cần file calibration đã điền |
| 5 | Tối ưu thời gian thực & demo | ⬜ | – | Đo FPS end-to-end, xuất video demo |

## Mốc quan trọng

| Mốc | Điều kiện hoàn thành | Ngày dự kiến | Ngày xong |
|---|---|---|---|
| M1 – Dataset sẵn sàng | `dataset.yaml` + nhãn test đã rà soát 100% | | |
| M2 – Detector đạt yêu cầu | mAP50 trên test ≥ mục tiêu đặt ở GĐ 2 | | |
| M3 – Tracking ổn định | IDSW thấp, track không đứt trên video test | | |
| M4 – Tốc độ có sai số chấp nhận được | sai số so với tham chiếu ≤ mục tiêu GĐ 4 | | |
| M5 – Chạy thời gian thực | ≥ 25 FPS end-to-end (hoặc mục tiêu đã thống nhất) | | |

## Rủi ro / vấn đề đang mở

| Vấn đề | Ảnh hưởng | Hướng xử lý | Trạng thái |
|---|---|---|---|
| Chưa có tốc độ thật (ground truth) | Không đo được sai số tốc độ | Quay thêm video có xe chạy tốc độ biết trước / GPS; hoặc đo bằng khoảng cách vạch kẻ | Mở |
| Chưa biết video nào camera đứng yên | Video camera rung không dùng homography cố định được | Bước 3 notebook 01 đo tự động + xem preview | Mở |
| Lớp `bicycle` (112 box) và `bus` (964 box, test chỉ 13) rất ít | Detector yếu ở lớp này, không đánh giá được trên test | Gộp lớp hoặc bổ sung dữ liệu ngoài | Mở |
| Nhóm A (quay đêm) không dùng được để đo tốc độ; nhóm B chỉ có 6.6 s trong test | Đánh giá tốc độ chỉ dựa vào nhóm B/C/D | Quay thêm video camera cố định, có cả cảnh đêm | Mở |
| Nhãn tự động sót xe máy nhỏ ở xa | mAP test bị sai lệch | Rà soát tay toàn bộ tập test | Mở |

## Cấu trúc thư mục

```
data/                 (chỉ còn trên Google Drive) video gốc + kết quả xử lý
notebook-colab/       notebook chạy trên Colab (01_data_preparation.ipynb, ...)
src/                  code python dùng lại (sau này)
model/                trọng số model đã train
docs/                 tài liệu theo dõi tiến độ (thư mục này)
references/           code tham khảo (multi-camera tracking)
```

Nhật ký thay đổi theo ngày: [nhat_ky.md](nhat_ky.md)
