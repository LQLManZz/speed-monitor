# Giai đoạn 2 – Chọn & huấn luyện Object Detection

**Trạng thái:** 🟨 đang làm (2a – chọn model gán nhãn) · **Phụ thuộc:** GĐ 1 (nhãn test đã rà soát)
Cập nhật lần cuối: 2026-11-27

## Mục tiêu (chốt khi bắt đầu)
- mAP50 trên tập test ≥ … ; recall lớp `motorcycle` ≥ …
- Tốc độ suy luận đủ cho thời gian thực khi ghép với tracker (mục tiêu chung ≥ 25 FPS)

## 2a. So sánh model gán nhãn nháp (notebook [`02_so_sanh_model_gan_nhan.ipynb`](../notebook-colab/02_so_sanh_model_gan_nhan.ipynb))

Mục đích: chọn model gán nhãn nháp cho train/val dựa trên số liệu đo trên **30 ảnh test gán nhãn tay**, không dựa trên điểm COCO.

- [x] Viết notebook 02 + test local (chỉ số kiểm tra đúng trên các ca tự tạo, chạy đủ 4 loại model)
- [x] Chạy lần 1 trên Colab: chọn 30 ảnh (8 + 7 + 8 + 7 ảnh từ 4 video test) – 2026-11-26
- [x] Đổi cách gán nhãn gốc: thay vì vẽ từ đầu (~2–3 giờ), model chạy trước và dự đoán được **gộp kiểu bỏ phiếu** thành nhãn nháp (`benchmark_cvat_nhap.zip`) → chỉ cần sửa (~30–45 phút) – 2026-11-27
- [x] Sửa nhãn nháp trên CVAT → `benchmark/gt_yolo.zip` (1415 box nháp → 1254 box gốc; giữ nguyên 1080, sửa/xoá 335, vẽ mới/chỉnh 174) – 2026-11-27
- [x] Chạy notebook 02 trên Colab, điền bảng dưới – 2026-11-27
- [x] Chọn model, ghi lý do vào bảng Quyết định
- [x] Gán nhãn lại train/val bằng `yolo26x_sahi` conf 0.25 (train 31 phút, val 6 phút; nhãn cũ ở `labels_cu_20261127_1641`)
- [ ] Chạy lại notebook 01 bước 7–8 (zip export + thống kê theo nhãn mới)

Ứng viên: YOLO11x, YOLO11x + SAHI, YOLO26x, YOLO26x + SAHI, RF-DETR Large. Điểm COCO mAP50-95 do tác giả công bố (chỉ để tham khảo): YOLO11x 54.7 · YOLO26x 57.5 · RF-DETR các bản lớn ~56–60+.

**Kết quả 2026-11-27** (30 ảnh, 1254 box gốc: car 383, motorcycle 815, bus 10, truck 45, bicycle 1; 530 xe nhỏ). mAP **không tính bicycle** (1 box). P/R/F1/Recall đo ở conf 0.35.

| Model | mAP50 | mAP50-95 | F1_max | conf tốt nhất | P | R | Recall xe nhỏ | Recall không xét lớp | ms/ảnh (T4) |
|---|---|---|---|---|---|---|---|---|---|
| yolo26x | **0.793** | **0.687** | **0.809** | 0.20 | 0.955 | 0.638 | 0.477 | 0.646 | 142 |
| yolo11x_sahi | 0.776 | 0.651 | 0.767 | 0.25 | 0.865 | 0.624 | 0.409 | 0.630 | 420 |
| yolo26x_sahi | 0.766 | 0.651 | 0.793 | 0.25 | 0.869 | **0.693** | **0.543** | **0.698** | 427 |
| rfdetr_large | 0.693 | 0.534 | 0.744 | 0.30 | 0.936 | 0.567 | 0.402 | 0.573 | **66** |
| yolo11x | 0.665 | 0.559 | 0.784 | 0.20 | 0.948 | 0.593 | 0.400 | 0.601 | 140 |

AP50 theo lớp (car / motorcycle / bus / truck): yolo26x 0.878 / 0.801 / 0.728 / 0.764 · yolo26x_sahi 0.801 / 0.775 / 0.822 / 0.665 · yolo11x 0.864 / 0.786 / 0.305 / 0.705.

**Nhận xét:**
- Bản chạy trên Colab xếp `yolo26x_sahi` đứng đầu (mAP50 0.813). Thứ hạng này **sai**: bicycle chỉ có 1 box nhưng vẫn được tính vào trung bình, và AP của nó (1.0 hoặc 0.0) làm mAP lệch tới 0.2. Đã sửa notebook: lớp có dưới 10 box không tính vào mAP. Đã tính lại trên đúng dữ liệu đó.
- `yolo26x` (không SAHI) xếp hạng box tốt nhất, F1 cao nhất, độ chính xác 0.955 và nhanh gấp 3 lần SAHI. `yolo26x_sahi` bắt được nhiều xe nhất, nhất là xe nhỏ (+7 điểm recall), đổi lại thêm box sai. Ở ngưỡng gán nhãn hai model ngang nhau về F1 (0.771 so với 0.765).
- Mô hình COCO tốt nhất cũng chỉ bắt ~65–70% số xe, và ~50% xe nhỏ → **bắt buộc fine-tune** trên dữ liệu của mình (GĐ 2b). Họ YOLO26 là điểm xuất phát hợp lý.
- RF-DETR Large nhanh nhất nhưng kém nhất ở dữ liệu này.

Nhãn nháp gộp: lấy box conf ≥ 0.3 của mọi model; box nào được ≥ 2 model cùng thấy (IoU ≥ 0.55) thì giữ. Toạ độ box là trung bình có trọng số theo conf, lớp chọn theo bỏ phiếu. Không dùng nháp của riêng một model, vì người sửa hay giữ nguyên box nháp và model đó sẽ được lợi. Cái giá: xe mà không model nào thấy dễ bị sót luôn, nên recall tuyệt đối có thể hơi cao; thứ hạng giữa các model vẫn so được.

Lưu ý khi đọc kết quả: 30 ảnh × ~28 xe ≈ 800 box. Đủ để so sánh `car` và `motorcycle`; `bus` và `bicycle` quá ít box nên không tin được AP của 2 lớp này.

## 2b. Checklist huấn luyện detector thời gian thực
Notebook: [`03_finetune_detector.ipynb`](../notebook-colab/03_finetune_detector.ipynb). Mặc định fine-tune YOLO26s @1280, 60 epoch, dừng sớm sau 15 epoch. Kết quả train lưu thẳng lên Drive `runs/<tên>`, Colab ngắt thì chạy lại để train tiếp. Model được chấm trên 30 ảnh nhãn chuẩn bằng đúng hàm chỉ số của notebook 02.

- [x] Viết notebook 03 + chạy thử local (YOLO26n, 1 epoch, CPU) – 2026-11-28
- [ ] Chạy notebook 03 trên Colab (YOLO26s @1280)
- [ ] Chốt mục tiêu chỉ số ở trên (sau khi có số đầu tiên)
- [x] Đánh giá baseline: model COCO chưa fine-tune trên 30 ảnh chuẩn (notebook 02 + notebook 03 BƯỚC 3)
- [ ] So sánh s / m và imgsz 640 / 960 / 1280 (độ chính xác vs FPS, notebook 03 BƯỚC 4)
- [ ] Fine-tune ứng viên tốt nhất
- [ ] Đánh giá trên test, phân tích lỗi theo lớp / kích thước xe / nhóm video
- [ ] Lưu trọng số vào `model/` + ghi cấu hình train
- [ ] Đạt mốc **M2**

## So sánh ứng viên

| Model | Kích thước | imgsz | mAP50 test | mAP50-95 test | FPS (T4) | Ghi chú |
|---|---|---|---|---|---|---|
| | | | | | | |

## Quyết định

| Ngày | Quyết định | Lý do |
|---|---|---|
| 2026-11-27 | Nhãn nháp train/val: `yolo26x_sahi`, conf 0.25 (đã chạy) | Recall cao nhất (0.69, xe nhỏ 0.54); F1 ở ngưỡng gán nhãn ngang `yolo26x`. Sót xe là lỗi khó sửa hơn box thừa khi rà soát |
| 2026-11-27 | mAP trong notebook 02 bỏ lớp có < 10 box gốc | bicycle 1 box làm sai thứ hạng; xếp lại thì `yolo26x` đứng đầu mAP50 |
| 2026-11-27 | Ứng viên detector thời gian thực ưu tiên họ YOLO26 | YOLO26x tốt nhất về mAP50/F1 trên dữ liệu thật, nhanh hơn SAHI 3 lần |
