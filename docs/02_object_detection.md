# Giai đoạn 2 – Chọn & huấn luyện Object Detection

**Trạng thái:** ⬜ chưa bắt đầu · **Phụ thuộc:** GĐ 1 (nhãn test đã rà soát)
Cập nhật lần cuối: 2026-11-26

## Mục tiêu (chốt khi bắt đầu)
- mAP50 trên tập test ≥ … ; recall lớp `motorcycle` ≥ …
- Tốc độ suy luận đủ cho thời gian thực khi ghép với tracker (mục tiêu chung ≥ 25 FPS)

## 2a. So sánh model gán nhãn nháp (notebook [`02_so_sanh_model_gan_nhan.ipynb`](../notebook-colab/02_so_sanh_model_gan_nhan.ipynb))

Mục đích: chọn model gán nhãn nháp cho train/val dựa trên số liệu đo trên **30 ảnh test gán nhãn tay**, không dựa trên điểm COCO.

- [x] Viết notebook 02 + test local (chỉ số kiểm tra đúng trên các ca tự tạo, chạy đủ 4 loại model)
- [ ] Gán nhãn tay `benchmark/benchmark_cvat.zip` trên CVAT (từ đầu, không dùng nhãn nháp) → `benchmark/gt_yolo.zip`
- [ ] Chạy notebook 02 trên Colab, điền bảng dưới
- [ ] Chọn model, ghi lý do vào bảng Quyết định
- [ ] (tuỳ chọn) gán nhãn lại train/val bằng model thắng, chạy lại notebook 01 bước 7–8

Ứng viên: YOLO11x, YOLO11x + SAHI, YOLO26x, YOLO26x + SAHI, RF-DETR Large. Điểm COCO mAP50-95 do tác giả công bố (chỉ để tham khảo): YOLO11x 54.7 · YOLO26x 57.5 · RF-DETR các bản lớn ~56–60+.

| Model | mAP50 | mAP50-95 | F1_max | conf tốt nhất | Recall xe nhỏ | Recall không xét lớp | ms/ảnh (T4) |
|---|---|---|---|---|---|---|---|
| yolo11x | | | | | | | |
| yolo11x_sahi | | | | | | | |
| yolo26x | | | | | | | |
| yolo26x_sahi | | | | | | | |
| rfdetr_large | | | | | | | |

Lưu ý khi đọc kết quả: 30 ảnh × ~28 xe ≈ 800 box. Đủ để so sánh `car` và `motorcycle`; `bus` và `bicycle` quá ít box nên không tin được AP của 2 lớp này.

## 2b. Checklist huấn luyện detector thời gian thực
- [ ] Chốt mục tiêu chỉ số ở trên
- [ ] Đánh giá baseline: model COCO pretrained (chưa fine-tune) trên tập test
- [ ] Liệt kê ứng viên và so sánh (bảng dưới)
- [ ] Fine-tune ứng viên tốt nhất trên `data/dataset.yaml`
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
| | | |
