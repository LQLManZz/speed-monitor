# Nhật ký triển khai

Ghi mới nhất lên trên. Mỗi mục: ngày · việc đã làm · kết quả / vấn đề · việc tiếp theo.

## 2026-11-28 (chiều)
- **Đã làm:**
  - Chạy lại notebook 01 bước 7: zip export đã có nhãn mới. Bước 8 lỗi `NameError: ketQuaChia` khi chạy riêng (biến tạo ở bước 4) → sửa: tự đọc lại `split.json`. `stats.csv` vẫn là số cũ, cần chạy lại bước 8.
  - Viết notebook 03 fine-tune YOLO26s @1280: chép dataset xuống ổ local, train lưu lên Drive (tự train tiếp nếu Colab ngắt), chấm điểm trên 30 ảnh chuẩn so với COCO gốc và các model notebook 02, điểm theo từng video, FPS + độ chính xác ở imgsz 640/960/1280, lưu `model/<tên>.pt` + `.json`. Chạy thử local OK.
  - Lỗi bắt được khi test: ultralytics 8.4 gọi `resume` trên lần train đã xong **không báo lỗi** mà lặng lẽ train mới → kiểm tra `epoch == -1` trong `last.pt` trước khi resume.
  - Chạy lại notebook 01 bước 8 (bản đã sửa): định dạng OK; train 65 664 box (+36% so với nhãn YOLO11x), val 11 307, test 8 865.
- **Tiếp theo:** chạy notebook 03 trên Colab (~2–3 giờ) → ghi kết quả.

## 2026-11-28
- **Đã làm:**
  - Đọc kết quả notebook 02 (chạy ngày 27): sửa 1415 box nháp thành 1254 box gốc cho 30 ảnh; train/val đã được gán lại bằng `yolo26x_sahi`, conf 0.25.
  - Phát hiện lỗi chỉ số: mAP tính cả lớp bicycle chỉ có 1 box, làm `yolo26x_sahi` lên đầu bảng sai. Sửa notebook (lớp < 10 box không tính vào mAP), tính lại trên dữ liệu Drive: `yolo26x` 0.793 > `yolo11x_sahi` 0.776 > `yolo26x_sahi` 0.766 > `rfdetr_large` 0.693 > `yolo11x` 0.665. Tắt log SAHI in lặp lại.
  - Quyết định giữ nhãn `yolo26x_sahi` đã gán (recall cao nhất, F1 ngang `yolo26x`).
- **Tiếp theo:** chạy lại notebook 01 bước 7–8 → rà soát nhãn test còn lại (279 ảnh) → GĐ 2b fine-tune.

## 2026-11-27
- **Đã làm:**
  - Chạy lần 1 notebook 02 trên Colab: chọn 30 ảnh benchmark, dừng ở bước nhập nhãn gốc như dự kiến.
  - Gán tay 30 ảnh từ đầu mất 2–3 giờ, quá lâu. Đổi notebook 02: chạy 5 model **trước**, gộp dự đoán kiểu bỏ phiếu (≥ 2 model đồng ý) thành nhãn nháp `benchmark_cvat_nhap.zip`, người làm chỉ cần sửa. Bước nhập nhãn có in thống kê số box đã sửa / giữ nguyên. Đã test local.
- **Tiếp theo:** chạy lại notebook 02 (khoảng 10 phút) → sửa `benchmark_cvat_nhap.zip` trên CVAT → `gt_yolo.zip` → chạy lại để có bảng so sánh.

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
