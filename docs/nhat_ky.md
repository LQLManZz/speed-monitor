# Nhật ký triển khai

Ghi mới nhất lên trên. Mỗi mục: ngày · việc đã làm · kết quả / vấn đề · việc tiếp theo.

## 2026-11-26 (tối)
- **Đã làm:**
  - Chạy notebook 01 trên Colab T4 với đủ 17 video: không lỗi; 2347 ảnh (train 1721 / val 317 / test 309), 64 785 box tự động.
  - Kiểm tra kết quả: video chuẩn hoá đều đạt chuẩn (30 fps, yuv420p, bt709); 11/17 video đoán là camera đứng yên; nhãn tự động sót xe nhỏ ở xa và nhiều xe ban đêm.
  - Đối chiếu đủ 17 video trên Drive (trùng dung lượng), chuyển `data/` local vào Thùng rác.
  - Viết notebook 02 so sánh 5 model gán nhãn (YOLO11x, YOLO26x, mỗi loại có/không SAHI, RF-DETR Large) trên 30 ảnh test gán nhãn tay. Thêm chỉ số F1_max để so sánh công bằng giữa các model có conf khác kiểu. Đã test local.
- **Tiếp theo:** gán nhãn tay 30 ảnh benchmark trên CVAT → chạy notebook 02 → chọn model gán nhãn.

## 2026-11-26
- **Đã làm:**
  - Khảo sát 17 video trong `data/` (4 nhóm nguồn, ~22.7 phút; có video VFR, video iPhone HDR HLG 10-bit).
  - Viết notebook `notebook-colab/01_data_preparation.ipynb`: chuẩn hoá video, kiểm tra camera, chia tập theo video, tách ảnh, auto-label YOLO11x, xuất zip CVAT, thống kê, mẫu calibration.
  - Sửa `.gitignore` (lỗi `!*.inbpy`, mẫu `*` chặn thư mục con) → theo dõi code/notebook/metadata nhỏ, bỏ qua video/ảnh.
  - Viết lại notebook theo quy ước code của dự án: chỉ cell code, tên biến camelCase Việt–Anh, comment nêu chức năng + lưu ý.
  - Tạo bộ tài liệu theo dõi tiến độ trong `docs/`.
- **Kết quả:** chạy thử toàn bộ notebook local trên 6 video ngắn – tất cả bước OK; sửa 3 lỗi (mất 3 s cuối video test, nguồn full range, tham số `half` deprecated).
- **Tiếp theo:** upload lên Drive, chạy notebook trên Colab với đủ 17 video, rà soát nhãn tập test.
