# 🚗 Ước lượng vận tốc xe từ camera đơn

**Phát hiện xe bằng YOLOv8, bám vết bằng ByteTrack, rồi tính vận tốc (km/h) bằng mô hình mặt đường (hiệu chỉnh camera ảo) lấy ý tưởng từ bài báo Tran et al. (2026).**

Đồ án môn Trí tuệ nhân tạo. Camera cố định nhìn dọc đường, xe đi lại gần hoặc ra xa camera. Hệ thống **không cần đo khoảng cách ngoài đường**: tỉ lệ mét/pixel được suy ra từ bề rộng khung xe (xe máy 0,71 m, ô tô 1,74 m, bus 2,45 m, tải 2,0 m) cùng góc nhìn và góc cúi của camera. Các hệ số chỉnh trực tiếp trên giao diện, lưu lại được, và có file hướng dẫn riêng (`HUONG_DAN_HE_SO.md`).

Với mỗi xe đi qua **vùng đo**, hệ thống ghi: loại xe, chiều đi, tốc độ, quãng đường và thời gian trong vùng. Ngoài ra có tốc độ trung bình theo loại xe, tốc độ dòng xe và tình trạng giao thông (thông thoáng / đông / kẹt).

## Mục lục
[Cách hoạt động](#cách-hoạt-động) · [Cấu trúc thư mục](#cấu-trúc-thư-mục) · [Cài đặt](#cài-đặt) · [Chạy giao diện](#chạy-giao-diện) · [Chỉnh hệ số](#chỉnh-hệ-số) · [Chạy dòng lệnh và đánh giá sai số](#chạy-dòng-lệnh-và-đánh-giá-sai-số) · [File CSV](#file-csv) · [Cấu hình](#cấu-hình) · [Kiểm thử](#kiểm-thử) · [Giả định và hạn chế](#giả-định-và-hạn-chế) · [Tài liệu tham khảo](#tài-liệu-tham-khảo)

## Cách hoạt động

1. **Nhận diện và bám vết:** YOLOv8 (`weights/best.pt`, 4 lớp: car, motorbike, bus, truck) + ByteTrack. Tên lớp lấy từ chính `best.pt`; ngưỡng tin cậy thấp (0,15) và `agnostic_nms` để ByteTrack nối ID tốt hơn. **ID hiển thị đếm tuần tự 1, 2, 3...** theo thứ tự xe xuất hiện.
2. **Điểm bám:** giữa cạnh dưới khung xe (chỗ xe chạm mặt đường).
3. **Mô hình mặt đường:** camera lỗ kim ở độ cao **H**, cúi xuống góc **pitch**, góc nhìn ngang **HFOV**. Mỗi điểm ảnh dưới đường chân trời đổi được sang vị trí (X, Z) trên mặt đường (xem `camera_model.py`). Khoảng cách tỉ lệ thuận với H nên đổi H hoặc k lúc đang chạy có tác dụng ngay.
4. **Độ cao H tự động:** với xe loại j có bề rộng thật W, khung rộng w pixel ở hàng v, ta có H = (f·W / w) · d(v). Mỗi xe đo xong đóng góp một giá trị (trung vị các mẫu của xe), H dùng để tính là **trung vị** trên các xe gần nhất (cần tối thiểu 8 xe; chưa đủ thì dùng H nhập tay). Đây là ý tưởng "kích thước trung vị của loại xe làm thước đo" của bài báo.
5. **Vùng đo:** chỉ đo xe có điểm bám nằm trong một băng ngang (mặc định từ 8% đến 40% chiều cao từ mép dưới). Xe ở xa quá thì nhỏ, sai số lớn nên bị bỏ ra ngoài.
6. **Tốc độ:** trong vùng đo, vị trí (X, Z) theo thời gian được khớp đường thẳng bền vững (Theil-Sen). Tốc độ = |độ dốc| × H × k × 3,6. Khi xe đang trong vùng đo, nhãn hiện tốc độ tức thời (có làm mượt); khi xe rời vùng đo (hoặc mất ID mà đã đủ mẫu), hệ thống **chốt kết quả cuối**, ghi vào CSV và giữ nhãn tốc độ đó trên khung xe.
7. **Điều kiện chốt:** tối thiểu 6 mẫu và 0,5 giây trong vùng đo. Xe vào vùng đo nhưng không đủ mẫu được đếm là "không đo được" (ghi vào file `_lost.csv`). Tốc độ dưới 2 km/h được ghi là 0 (xe đứng); trên 120 km/h bị đánh `hop_le = 0` và không tính vào thống kê.
8. **Thống kê:** tốc độ trung bình theo loại xe, tốc độ dòng xe là trung bình có trọng số theo số xe của từng loại (công thức 37, 38 của bài báo), tình trạng: kẹt (< 15 km/h), đông (< 30 km/h), thông thoáng.
9. **Mốc thời gian:** file video dùng `số frame / FPS`; webcam / IP camera dùng đồng hồ thật, vì FPS của luồng mạng không ổn định.

## Cấu trúc thư mục

```text
speed_monitor/
├── main.py                       # Mở giao diện
├── evaluate.py                   # Dòng lệnh: chạy trên video, xuất CSV + video có nhãn + sai số
├── requirements.txt              # Thư viện cần cài
├── README.md                     # Tài liệu này
├── HUONG_DAN_HE_SO.md            # Hướng dẫn chỉnh hệ số, hệ số nào ảnh hưởng mạnh nhất
├── calibration.json              # "Mặc định của bạn" (tự sinh khi bấm "Lưu làm mặc định", không bắt buộc)
├── presets/                      # Các bộ hệ số có tên, mỗi bộ một file .json (tự sinh, không bắt buộc)
├── .gitignore                    # Loại trừ video, log, cache khỏi Git
│
├── speed_monitor/                # Mã nguồn chính
│   ├── __init__.py               # Đánh dấu package, ghi phiên bản
│   ├── config.py                 # Giá trị mặc định và hằng số kỹ thuật
│   ├── camera_model.py           # Hình học camera -> mặt đường; hệ số hiệu chỉnh (đọc / lưu calibration.json)
│   ├── presets.py                # Bộ hệ số có tên (presets/) và liên kết video -> bộ hệ số
│   ├── video_source.py           # Mở webcam / IP / file, đổi IP rút gọn thành URL, cấp mốc thời gian cho frame
│   ├── processor.py              # YOLO + ByteTrack, chỉ trả về danh sách xe (không biết gì về tốc độ)
│   ├── speed_estimator.py        # Vùng đo, tính tốc độ, tự tính H, thống kê (hàm thuần, dễ kiểm thử)
│   ├── pipeline.py               # Nối các bước cho một frame; giao diện và dòng lệnh cùng dùng
│   ├── drawing.py                # Vẽ vùng đo, đường chân trời, khung xe, nhãn tốc độ đỏ
│   ├── recorder.py               # Ghi CSV mỗi phiên (và _lost.csv)
│   ├── session_log.py            # File JSON tóm tắt phiên: hệ số, lần đổi thông số, thống kê cuối
│   ├── camera_worker.py          # Luồng nền cho giao diện (không làm đơ cửa sổ)
│   └── app.py                    # Cửa sổ customtkinter duy nhất
│
├── tests/                        # Kiểm thử đơn vị (không cần model hay camera)
│   ├── simulation.py             # Mô phỏng camera + xe chạy tốc độ biết trước
│   ├── test_speed.py             # Hình học, tốc độ, tự tính H, hệ số, thống kê, sai số
│   ├── test_presets.py           # Lưu / nạp / xóa bộ hệ số, liên kết video, cảnh báo đánh giá trùng video
│   ├── test_session_log.py       # File JSON phiên: lần đổi thông số, thống kê cuối, ghi an toàn
│   ├── test_playback.py          # Đồng bộ phát file video: chờ, bỏ frame ở chế độ mượt / chính xác
│   ├── test_source.py            # Đọc địa chỉ IP rút gọn, mốc thời gian video
│   └── test_pipeline.py          # Pipeline với bộ nhận diện giả, ghi CSV
│
├── weights/                      # Đặt best.pt (YOLOv8 đã huấn luyện) vào đây
├── video/                        # Video chạy thử và video có tốc độ thật (không đưa lên Git)
├── logs/                         # CSV, JSON tóm tắt và video kết quả của từng phiên
└── docs/                         # Ảnh chụp, kết quả huấn luyện, hình cho báo cáo
```

## Cài đặt

**Yêu cầu:** Python 3.10 trở lên; GPU NVIDIA khuyến nghị (không có thì chạy CPU, chậm hơn).

```powershell
pip install -r requirements.txt
# GPU NVIDIA: cài thêm PyTorch bản CUDA
pip install torch torchvision --extra-index-url https://download.pytorch.org/whl/cu121
```

Chép `best.pt` vào `weights/` và video của bạn vào `video/`. Khi chạy, terminal in dòng `[Detector] Các lớp của model: {...}`; tên lớp nên là `car`, `motorbike`, `bus`, `truck` để khớp bảng bề rộng xe.

## Chạy giao diện

```powershell
python main.py
```

Cột trái gồm nguồn video, trạng thái và hai tab; cột phải là video (chiếm phần lớn cửa sổ).

1. Nhập nguồn video vào ô trên cùng, hoặc chọn từ danh sách "Video mẫu":

| Gõ | Nguồn |
|---|---|
| `0` | Webcam |
| `192.168.1.5` | IP camera: tự đổi thành `http://192.168.1.5:8080/video` |
| `192.168.1.5:4747` | Đổi cổng: `http://192.168.1.5:4747/video` |
| `http://...` hoặc `rtsp://...` | Giữ nguyên |
| `test1.mp4` | File trong `video/` |

   Cổng và đường dẫn mặc định (`8080`, `/video`, của ứng dụng IP Webcam trên Android) đổi được trong `config.py`.
2. Bấm **Start**. Công tắc **"Chạy mượt"** quyết định cách phát file video khi máy xử lý chậm hơn FPS của video: bật thì bỏ bớt frame để video chạy đúng tốc độ thực (mặc định), tắt thì không bỏ frame nào nên video có thể chạy chậm hơn nhưng nhiều dữ liệu hơn (dùng khi đánh giá). Dòng trạng thái hiện "x FPS (video gốc y FPS)" để bạn thấy máy theo kịp hay không. Trên video:
   - **băng vàng** là vùng đo, kèm khoảng cách tới camera (ví dụ "cach cam 14 - 28 m");
   - **đường nét đứt xanh lơ** là đường chân trời theo góc cúi đang đặt (để căn góc cúi);
   - mỗi xe có khung, ID, và **nhãn tốc độ màu đỏ** (`dang do...` khi mới vào vùng đo chưa đủ mẫu).
3. **Tab Log:** số xe đã đo, tốc độ dòng xe và tình trạng, thống kê theo loại xe (số xe, trung bình, nhỏ nhất, lớn nhất), xe không đo được, các xe vừa đo xong kèm tốc độ. Log nằm trong ô cuộn nên không làm nhỏ video.
4. **Tab Hệ số:** 3 hệ số cần chỉnh (góc cúi, HFOV, k) và phần nâng cao ẩn; xem mục "Chỉnh hệ số".

Chạy trực tiếp từ IP camera phù hợp để **demo**, vì độ trễ mạng làm lệch mốc thời gian. Để **đo sai số**, hãy quay video lưu thành file rồi chạy bằng `evaluate.py`.

## Chỉnh hệ số

Tab **Hệ số** mặc định chỉ hiện **3 hệ số**. Chỉnh bằng cách **nhấp hoặc kéo** thanh trượt đến đúng giá trị (lăn chuột không làm đổi giá trị). Mọi thay đổi có tác dụng ngay ở frame kế tiếp. Cách lưu và chuyển đổi giữa các video xem mục "Bộ hệ số" bên dưới.

| Hệ số | Loại | Ý nghĩa | Mặc định |
|---|---|---|---|
| **Góc cúi** | Thông số camera | Kéo cho đường chân trời (nét đứt xanh lơ) khớp điểm hội tụ của đường | 10° |
| **HFOV** | Thông số camera | Góc nhìn ngang của camera, suy ra tiêu cự pixel | 65° |
| **k** | Hệ số bù | Chỉnh cuối cùng: k = tốc độ thật / tốc độ đo | 1,00 |

Dòng đầu của tab hiện H đang dùng và khoảng cách vùng đo tới camera, để đối chiếu với thực tế. Công tắc **"Hiện hệ số nâng cao"** mở thêm độ cao H, vùng đo và bề rộng xe; các hệ số này đã có giá trị hợp lý nên thường không cần chỉnh (xem bảng dưới).

**Góc cúi và HFOV là hai hệ số nhạy nhất** (góc cúi lệch 1° làm tốc độ lệch khoảng 5 - 6% trong mô phỏng). Giải thích từng hệ số bằng ví dụ, cách quay video bằng điện thoại, xử lý từng tình huống và số liệu độ nhạy nằm trong `HUONG_DAN_HE_SO.md`. Nguyên tắc: chỉnh trên **một** video chuẩn, kiểm tra trên các video tốc độ khác.

### Bộ hệ số (lưu và chuyển đổi giữa các video)

Hệ số phụ thuộc vào **cách đặt camera** (vị trí, góc, mức zoom), nên các video quay cùng một chỗ dùng chung được một bộ. Có ba khái niệm:

| Khái niệm | Là gì | Lưu ở đâu |
|---|---|---|
| **Mặc định gốc** | Giá trị ban đầu của chương trình (góc cúi 10°, HFOV 65°, k = 1) | `config.py`, không đổi |
| **Mặc định của bạn** | Bộ tự nạp mỗi lần mở chương trình | `calibration.json` |
| **Bộ có tên** | Bộ hệ số cho từng cách đặt camera, ví dụ "cầu rộng ban ngày" | `presets/<tên>.json` |

Đầu tab Hệ số có một hàng điều khiển:

- **Danh sách chọn bộ**: chọn một bộ để áp dụng ngay (chỉ áp dụng tạm thời, chưa ghi đè gì).
- **↺ Gốc**: đưa các thanh trượt về mặc định gốc, không lưu gì. Chọn lại bộ trong danh sách để hoàn tác.
- **Lưu làm mặc định**: ghi hệ số hiện tại vào `calibration.json`.
- **Lưu thành...**: đặt tên rồi lưu thành bộ có tên. Hộp thoại cho ghi thêm tốc độ thật khi chỉnh và **gắn bộ với video đang chọn**: lần sau chọn video đó, bộ hệ số tự được nạp (nếu bạn đang có chỉnh sửa chưa lưu thì không tự nạp, chỉ báo).
- **Xóa**: xóa bộ đang chọn; hệ số đang chỉnh không bị mất.

Khi bạn kéo thanh trượt, dòng "● đã chỉnh, chưa lưu" hiện lên. Mỗi bộ lưu kèm ghi chú: video dùng để chỉnh, tốc độ thật, ngày lưu. Nếu bạn chạy bộ đó trên chính video đã dùng để chỉnh, giao diện và `evaluate.py` cảnh báo rằng sai số sẽ đẹp hơn thực tế. Độ cao H tự tính nên không cần lưu vào bộ.

### Hệ số cố định (không cần chỉnh)

| Hệ số | Giá trị / cách có | Vì sao cố định |
|---|---|---|
| Bề rộng thật theo loại xe | 0,71 / 1,74 / 2,45 / 2,0 m (xe máy / ô tô / bus / tải) | Lấy từ Table 1 của bài báo, là "thước đo" tỉ lệ |
| Độ cao camera H | Tự tính từ bề rộng xe, trung vị trên các xe gần nhất (cần ≥ 8 xe) | Không cần đo ngoài đường; nhập tay chỉ là dự phòng lúc chưa đủ xe |
| Vùng đo | 8% - 40% chiều cao từ mép dưới | Đủ dài và đủ gần camera cho đa số cảnh |
| Điều kiện chốt kết quả | Tối thiểu 6 mẫu và 0,5 giây trong vùng đo | Tránh kết quả từ quá ít dữ liệu |
| Xe đứng / không hợp lệ | Dưới 2 km/h ghi 0; trên 120 km/h bị loại | Khung nhận diện luôn rung nhẹ; loại số phi lý |
| Ngưỡng tình trạng dòng xe | Dưới 15 km/h là kẹt, dưới 30 km/h là đông | Ngưỡng tham khảo, đổi trong `config.py` |

## Chạy dòng lệnh và đánh giá sai số

```powershell
python evaluate.py --source test1.mp4 --true-speed 40
python evaluate.py --source test1.mp4 --true-speed 40 --pitch 9 --hfov 70 --k 1.05
python evaluate.py --source test2.mp4 --true-speed 50 --preset "Cầu rộng"
python evaluate.py --list-presets
```

Hệ số lấy từ `calibration.json` (mặc định của bạn) hoặc từ bộ có tên khi dùng `--preset`; tham số dòng lệnh ghi đè lên trên cùng:

| Tham số | Ý nghĩa |
|---|---|
| `--source` | File trong `video/`, đường dẫn, IP camera hoặc `0` |
| `--true-speed` | Tốc độ thật (km/h) nếu biết, để tính sai số |
| `--max-frames` | Dừng sau N frame |
| `--no-video` | Không xuất video có nhãn |
| `--preset` | Tên bộ hệ số trong `presets/` |
| `--list-presets` | Liệt kê các bộ hệ số đã lưu rồi thoát |
| `--calib` | File hệ số khác (mặc định `calibration.json`) |
| `--hfov`, `--pitch` | Góc nhìn ngang, góc cúi (độ) |
| `--height`, `--manual-height` | Độ cao camera (m); `--manual-height` tắt chế độ tự động |
| `--k` | Hệ số chung |
| `--zone-top`, `--zone-bottom` | Cạnh trên / dưới vùng đo (% từ mép dưới) |

Kết quả: file CSV, file JSON tóm tắt phiên và video có nhãn trong `logs/`, cùng báo cáo trên màn hình (tên bộ hệ số, H đã dùng, số xe đo được theo loại, tốc độ dòng xe, xe không đo được, và nếu có `--true-speed` thì độ lệch trung bình, sai số tuyệt đối trung bình và phần trăm, trung vị).

**Cách có tốc độ thật để đánh giá:** quay vài video xe đi với tốc độ cố định đọc từ đồng hồ (ví dụ 30, 40, 50 km/h) qua vùng đo. Chỉnh hệ số trên một video, rồi chạy `evaluate.py` cho các video còn lại mà **không chỉnh lại**; nếu sai số lệch chiều khác nhau ở các tốc độ khác nhau thì lỗi nằm ở hình học (góc cúi, HFOV), không sửa được bằng k.

## File CSV

Mỗi dòng là một xe đã chốt kết quả khi rời vùng đo:

| Cột | Ý nghĩa |
|---|---|
| `thoi_diem_s` | Thời điểm chốt (giây từ đầu phiên) |
| `id` | ID hiển thị (đếm từ 1) |
| `loai_xe` | car / motorbike / bus / truck |
| `huong` | `lai_gan`, `ra_xa` hoặc `dung` (xe đứng) |
| `t_vao_vung_s`, `t_ra_vung_s` | Thời điểm mẫu đầu / cuối trong vùng đo |
| `thoi_gian_trong_vung_s` | Thời gian xe ở trong vùng đo |
| `quang_duong_m` | Quãng đường ước lượng đã đi trong vùng đo |
| `toc_do_kmh` | Tốc độ cuối cùng |
| `do_cao_cam_m` | Độ cao camera H đã dùng để tính |
| `h_tu_dong` | 1 nếu H tự tính từ bề rộng xe, 0 nếu nhập tay |
| `hop_le` | 1 nếu tốc độ không vượt 120 km/h |
| `bo_he_so` | Tên bộ hệ số đã dùng (`mac_dinh` nếu là mặc định của bạn) |
| `goc_cui_do`, `hfov_do`, `k` | Góc cúi, HFOV và k **tại thời điểm xe được chốt**, nên mỗi dòng tự nói rõ mình tính với hệ số nào, kể cả khi bạn chỉnh giữa lúc đang chạy |

File `speed_*_lost.csv` (chỉ tạo khi có xe không đo được) gồm `id`, `loai_xe`, `ly_do` (`it_mau`: vào vùng đo nhưng quá ít mẫu hoặc quá ngắn).

### File JSON tóm tắt phiên

Mỗi phiên có thêm `speed_*.json` cùng tên với CSV. CSV ghi từng xe (nhiều dòng, mở bằng Excel để vẽ biểu đồ); JSON chỉ ghi những thứ quan trọng và ít bản ghi, có thụt lề cho dễ đọc:

| Khóa | Nội dung |
|---|---|
| `phien` | Thời gian bắt đầu / kết thúc, trạng thái (`dang_chay`, `het_video`, `dung`, `loi`), nguồn video, tên file CSV, tên bộ hệ số, chế độ phát (`che_do_phat`: `muot` hoặc `chinh_xac`) |
| `he_so_ban_dau` | Toàn bộ hệ số lúc bắt đầu phiên (góc cúi, HFOV, k, H, vùng đo, bề rộng xe) |
| `thay_doi_thong_so` | Các lần đổi thông số giữa phiên: thời điểm trong video, hệ số nào, từ giá trị nào sang giá trị nào, có đổi bộ hệ số không |
| `ket_qua` | Thống kê cuối phiên: theo loại xe, tốc độ dòng xe và tình trạng, xe không đo được, H cuối cùng, vùng đo, số frame đã bỏ qua (`frame_bo_qua`, chỉ với file video); nếu chạy `evaluate.py --true-speed` thì có thêm sai số so với tốc độ thật |

Một lần đổi thông số chỉ được ghi khi giá trị đã **yên khoảng 1 giây**, nên kéo thanh trượt liên tục chỉ sinh một bản ghi (giá trị cuối), và đổi rồi quay về giá trị cũ thì không ghi gì. File được ghi qua file tạm rồi đổi tên, nên luôn là JSON hợp lệ dù chương trình bị tắt giữa chừng (lúc đó `ket_thuc` là `null`). Nhờ file này, mỗi kết quả đều truy lại được là chạy với hệ số nào.

## Cấu hình

Hệ số hiệu chỉnh chỉnh trên giao diện. Giá trị mặc định và hằng số kỹ thuật nằm trong `speed_monitor/config.py`:

| Tham số | Mặc định | Ý nghĩa |
|---|---|---|
| `DEFAULT_HFOV_DEG`, `DEFAULT_PITCH_DEG`, `DEFAULT_HEIGHT_M`, `DEFAULT_K` | 65, 10, 7, 1 | Giá trị ban đầu của các hệ số |
| `DEFAULT_ZONE_TOP_PCT`, `DEFAULT_ZONE_BOTTOM_PCT` | 40, 8 | Vùng đo ban đầu |
| `VEHICLE_WIDTH_M` | 0,71 / 1,74 / 2,45 / 2,0 | Bề rộng thật: xe máy / ô tô / bus / tải |
| `MIN_SAMPLES`, `MIN_SPAN_S` | 6, 0,5 | Tối thiểu mẫu và thời gian trong vùng đo để chốt kết quả |
| `MAX_GAP_S` | 1,0 | Mất dấu xe lâu hơn mức này thì bỏ mẫu cũ, đo lại |
| `STALE_AFTER_S` | 3,0 | Xe vắng mặt quá lâu thì chốt (nếu đủ mẫu) và xóa trạng thái |
| `STOP_KMH`, `MAX_VALID_KMH` | 2, 120 | Dưới mức đầu coi là xe đứng; trên mức sau là không hợp lệ |
| `AUTO_HEIGHT_MIN_TRACKS`, `AUTO_HEIGHT_MAX_TRACKS` | 8, 60 | Số xe tối thiểu để dùng H tự động, số xe gần nhất được giữ |
| `TRAFFIC_THRESHOLDS` | (15, 30) | Ngưỡng km/h: dưới 15 là kẹt, dưới 30 là đông |
| `DETECT_CONF`, `AGNOSTIC_NMS` | 0,15, True | Ngưỡng tin cậy của YOLO; mỗi xe chỉ giữ một khung |
| `PROCESS_WIDTH` | 960 | Thu nhỏ khung hình về chiều rộng này trước khi xử lý |
| `SMOOTH_PLAYBACK_DEFAULT`, `SMOOTH_MAX_FRAME_SKIP` | True, 5 | Công tắc "Chạy mượt" ban đầu; số frame tối đa bỏ qua mỗi vòng khi xử lý không kịp |
| `MAX_FRAME_SKIP` | 0 | Số frame bỏ qua ở chế độ chính xác (0 = không bỏ; video chạy chậm hơn thực tế nếu máy không kịp, tốc độ đo vẫn đúng) |
| `USE_HALF_PRECISION` | True | Dùng FP16 khi có GPU NVIDIA để nhận diện nhanh hơn; tự quay về FP32 nếu máy không hỗ trợ |
| `IP_DEFAULT_PORT`, `IP_DEFAULT_PATH` | 8080, `/video` | Mặc định khi gõ IP rút gọn |
| `LOOP_VIDEO_FILES` | False | True = video file tự phát lại từ đầu |

## Kiểm thử

```powershell
python -m unittest discover -s tests -t . -v
```

Các test không cần model hay camera. Phần chính là **mô phỏng camera** (`tests/simulation.py`): dựng camera có độ cao và góc cúi đã biết, cho xe chạy với tốc độ biết trước, rồi kiểm tra thuật toán khôi phục đúng tốc độ, kể cả khi có nhiễu, ở các làn và hướng khác nhau, và kiểm tra H tự động tìm lại đúng độ cao camera. Ngoài ra có test cho hình học, lưu / nạp / kẹp hệ số, bộ hệ số có tên và liên kết video, thống kê, mốc thời gian video, cách đọc IP rút gọn, pipeline với bộ nhận diện giả và ghi CSV.

## Giả định và hạn chế

- Camera cố định, không xoay ngang (roll = 0), không méo ống kính; mặt đường phẳng. Hướng đường không cần song song trục khung hình vì tốc độ là độ dài vector trên mặt đường.
- Mọi xe cùng loại được coi là có cùng bề rộng. Khung YOLO thường rộng hơn thân xe nên tốc độ có thể thấp hệ thống; hệ số k và bề rộng xe là chỗ để bù.
- Góc cúi và HFOV phải nhập (căn bằng mắt theo đường chân trời) thay cho việc tìm điểm triệt tiêu tự động như bài báo; hai hệ số này nhạy nhất.
- Các con số độ nhạy trong `HUONG_DAN_HE_SO.md` là từ mô phỏng, chỉ cho biết bậc độ lớn; sai số ngoài thực tế phải đo bằng video có tốc độ thật.
- Xe bị che khuất hoặc đổi ID trong vùng đo có thể không đo được (xem file `_lost.csv`).
- Xe ở xa (ngoài vùng đo) không được đo. Xe đứng chờ trong vùng đo được ghi 0 km/h khi rời vùng đo hoặc mất dấu.
- Chạy qua mạng (IP camera) có độ trễ không ổn định, không phù hợp để đánh giá sai số.

## Tài liệu tham khảo

Tran et al., *Traffic flow velocity estimation by virtually calibrated monocular surveillance cameras*, Discover Artificial Intelligence, 2026, 6:273.

Phần lấy từ bài báo: bảng kích thước xe (Table 1), dùng kích thước trung vị của từng loại xe làm thước đo tỉ lệ (PPMR), tốc độ trung bình theo loại xe và theo dòng xe (công thức 37, 38). Phần làm khác: không dựng hộp 3D, KLT và Hough; thay vào đó dùng mô hình mặt đường rút gọn với góc cúi và HFOV chỉnh tay.