# Giai đoạn 4 – Hiệu chỉnh pixel→mét & ước lượng tốc độ

**Trạng thái:** 🟨 đang làm: đã ghép tracking với thuật toán tốc độ của speed-monitor (notebook 05 + app local); **chưa có tốc độ thật để chỉnh hệ số k** · **Phụ thuộc:** GĐ 3 ✅
**Notebook:** [`notebook-colab/05_uoc_luong_toc_do.ipynb`](../notebook-colab/05_uoc_luong_toc_do.ipynb) · **App local:** [`src/chay_speed_monitor.py`](../src/chay_speed_monitor.py) + [`src/tracking_xe.py`](../src/tracking_xe.py)
Cập nhật lần cuối: 2026-12-01

## Mục tiêu (chốt khi bắt đầu)
- Sai số tốc độ trung bình ≤ … km/h so với tham chiếu
- Chỉ áp dụng cho video `usable_for_speed = True` (camera đứng yên)

## Cách tính tốc độ (thuật toán của speed-monitor, không đổi)

`references/speed-monitor` (repo `anhtuanp-99/speed-monitor`, không commit vào dự án này): camera lỗ kim ở độ cao H, cúi góc `pitch`, góc nhìn ngang HFOV → mỗi điểm đáy giữa box đổi sang vị trí (X, Z) trên mặt đường; tốc độ = độ dốc Theil-Sen của (X, Z) theo thời gian × H × k. Chỉ đo trong vùng đo (băng 8–40% chiều cao từ mép dưới), cần ≥ 8 mẫu và ≥ 0.5 s; < 2 km/h ghi 0, > 120 km/h bị loại. H tự tính từ bề rộng khung xe (xe máy 0.71 m, ô tô 1.74 m). Không cần đo điểm ngoài đường → **bỏ hướng homography 4 điểm** (`data/metadata/calibration/*.json` không dùng nữa).

## Checklist
- [x] Ghép: app speed-monitor chạy với detector + tracker của dự án (`src/chay_speed_monitor.py`, thay lớp `Detector`, không sửa code speed-monitor) – 2026-12-01, chạy thử CPU 198 frame OK
- [x] Ghép: notebook 05 đọc tracks CSV đã lọc box + ghép track, chạy `SpeedEstimator` của speed-monitor – 2026-12-01, chạy thử local CPU đủ 3 video
- [x] Đổi tên lớp `motorcycle` → `motorbike`, thêm bề rộng `bicycle` 0.6 m
- [x] Góc cúi tự tính từ điểm hội tụ quỹ đạo xe (thay kéo thanh trượt bằng mắt)
- [x] Vùng mặt đường (đa giác) cho 3 video đo tốc độ → bỏ box ma trên vỉa hè
- [x] Không tính xe < 5 km/h vào tốc độ dòng xe
- [x] Chạy notebook 05 trên Colab – 2026-12-01: số giống hệt bản chạy local; ra `data/toc_do/` (CSV tốc độ 3 cách chạy, `ket_qua_toc_do.csv`, 3 video nhãn tốc độ 30 s, 3 bộ hệ số preset)
- [x] Xem thử frame video nhãn tốc độ: đường chân trời tự tính đi qua chỗ mép đường hội tụ, viền vùng mặt đường bỏ đúng vỉa hè, xe đỗ sát lề ra 0 km/h (đã bị loại khỏi tốc độ dòng xe). Tốc độ xe máy p5–p95: `IMG_0170` 8.6–36.5 km/h (max 46.9), `IMG_9470` 9.7–43.3 km/h (max 53.9)
- [ ] Xem hết video nhãn tốc độ bằng mắt (xe nào tốc độ vô lý?)
- [ ] **Chọn nguồn tốc độ thật** (xe chạy tốc độ biết trước + GPS / quãng đường vạch kẻ đo được) → chỉnh k, đo sai số
- [ ] Đạt mốc **M4**

## Ghép tracking với speed-monitor (2026-12-01)

| Việc | Làm thế nào |
|---|---|
| Detector + tracker | App: `DetectorXe` (src/chay_speed_monitor.py) gọi `BoTrackXe` (src/tracking_xe.py) = YOLO26s @1280 conf 0.1 → `locBoxLongNhau` → BoT-SORT theo `tracker_chon.yaml`; thay `speed_monitor.processor.Detector` lúc chạy. Notebook 05: "detector giả" đọc tracks CSV |
| Ghép track | Chỉ notebook 05 (đọc `<tracker>_ghep` CSV). App thời gian thực không có (cần đợi 2 s) |
| Ảnh 1080p | App không thu nhỏ về 960 như speed-monitor (`PROCESS_WIDTH`), vì detector train @1280 |
| Tên lớp | `motorcycle` → `motorbike`; thêm `bicycle` 0.6 m |
| Box ma trên vỉa hè | Notebook 05: chỉ lấy điểm đáy nằm trong đa giác mặt đường (`heSoVideo[...]["vung_duong"]`). App: chưa có |
| Góc cúi | Notebook 05: tự tính. Quỹ đạo xe chạy thẳng song song hội tụ ở 1 điểm trên đường chân trời → trung vị hàng giao điểm từng cặp quỹ đạo → `pitch = atan((cy − v0) / f)` |
| Độ cao H | Notebook 05: trung vị phiếu H của **mọi** xe trong video (app chỉ giữ 60 xe gần nhất: trên `IMG_9470` H trôi 4.5 → 6.9 m theo thời gian) |
| Dùng lại hệ số trong app | Notebook 05 lưu `data/toc_do/he_so/<video>.json` đúng định dạng preset → chép vào `references/speed-monitor/presets/` |
| Code speed-monitor trên Colab | Chép thư mục `speed_monitor/` lên Drive `code/speed_monitor` (ghi nguồn + commit trong `code/NGUON_speed_monitor.txt`) |

## Kết quả (notebook 05 trên Colab, 2026-12-01 – giống hệt bản chạy thử local CPU)

HFOV 65°, k = 1 (chưa chỉnh), góc cúi và H tự tính, cùng hệ số cho cả 3 cách chạy của mỗi video. "Xe chạy" = bỏ xe < 5 km/h.

| Video | Cách chạy | Số xe đo | Không đo được | < 5 km/h | TB mọi xe | TB xe chạy | Trung vị xe máy | Trung vị ô tô | Góc cúi | H (m) |
|---|---|---|---|---|---|---|---|---|---|---|
| IMG_9470 | **buf60_loc_ghep + vùng đường** | 541 | 21 | 15 | 27.3 | **28.0** | 28.6 (478) | 26.9 (45) | 7.9° | 5.21 |
| | buf60_loc_ghep, cả khung | 570 | 39 | 43 | 25.9 | 28.0 | 28.5 | 26.9 | | |
| | bytetrack + vùng đường | 615 | 110 | 17 | 27.7 | 28.4 | 28.9 | 27.3 | | |
| IMG_0170 | **buf60_loc_ghep + vùng đường** | 210 | 22 | 2 | 23.5 | **23.7** | 24.9 (164) | 20.7 (37) | 6.5° | 4.00 |
| | buf60_loc_ghep, cả khung | 231 | 48 | 23 | 21.2 | 23.5 | 24.9 | 18.3 | | |
| | bytetrack + vùng đường | 272 | 85 | 3 | 23.9 | 24.2 | 24.9 | 19.0 | | |
| 1K79VO8VT | **buf60_loc_ghep + vùng đường** | 19 | 2 | 1 | 25.0 | **26.4** | 26.5 (14) | 24.2 (3) | 9.0° | 4.50 |

**Nhận xét:**
- Phân bố tốc độ xe máy 10–45 km/h, đỉnh 25–30 km/h: **hợp lý cho đường nội thành**. Chưa biết sai số tuyệt đối vì chưa có tốc độ thật.
- **Box ma ảnh hưởng đến đếm xe, gần như không ảnh hưởng đến tốc độ:**
  - ByteTrack đếm thừa 14–30% xe (615 so với 541, 272 so với 210) vì 1 xe bị cắt thành nhiều ID hoặc có box trùng; "không đo được" gấp 4–5 lần.
  - Trung vị tốc độ theo loại xe chỉ lệch ≤ 0.4 km/h.
  - Không dùng vùng mặt đường: số xe < 5 km/h tăng 3–10 lần (xe đỗ, người trên vỉa hè), kéo TB mọi xe xuống 1.4–2.3 km/h. Bỏ xe < 5 km/h thì TB xe chạy gần như không đổi.
- **Độ cao H là nguồn sai số lớn nhất:**
  - Phiếu H từng xe trải rộng 3.1–8.7 m (p10–p90).
  - `IMG_0170` và `1K79VO8VT` quay cùng cầu vượt nhưng H tự tính 4.0 / 4.5 m (khác góc máy).
  - Tốc độ tỉ lệ thuận với H → cần đo độ cao cầu vượt thật, hoặc chỉnh k bằng xe có tốc độ biết trước.
- `1K79VO8VT` chỉ 6.6 s, 7 quỹ đạo thẳng → góc cúi tự tính kém tin cậy hơn 2 video kia.
- App thời gian thực (`src/chay_speed_monitor.py`, chạy thử CPU, video `1K79VO8VT`) đo được 18 xe. Video nhãn tốc độ đúng như app gốc. Hệ số lúc đó là `calibration.json` của speed-monitor (H 7 m nhập tay) nên xe máy 43 km/h → **phải nạp bộ hệ số notebook 05 lưu** trước khi đo.

## Quyết định

| Ngày | Quyết định | Lý do |
|---|---|---|
| 2026-12-01 | Dùng thuật toán tốc độ của speed-monitor, không làm homography 4 điểm | Đã có sẵn, không cần đo ngoài đường; chỉ cần góc cúi / HFOV / k |
| 2026-12-01 | Không sửa code speed-monitor: app thay lớp `Detector` lúc chạy, notebook 05 dùng "detector giả" đọc tracks CSV | Repo của người khác; cập nhật speed-monitor không phải ghép lại |
| 2026-12-01 | Góc cúi tự tính từ điểm hội tụ quỹ đạo xe | Kéo thanh trượt bằng mắt mất thời gian và không lặp lại được; lệch 1° → tốc độ lệch 5–6% |
| 2026-12-01 | H cố định = trung vị phiếu của mọi xe trong video (notebook 05) | H của 60 xe gần nhất trôi 4.5–6.9 m trong 1 video → tốc độ cùng 1 xe phụ thuộc lúc nó đi qua |
| 2026-12-01 | Vùng mặt đường + bỏ xe < 5 km/h khỏi thống kê dòng xe | Box ma còn lại chủ yếu trên vỉa hè (GĐ 3) |
