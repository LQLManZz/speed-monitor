# Hướng dẫn hệ số và cách quay video

File này giải thích **từng hệ số là gì, để làm gì, tính thế nào**, rồi hướng dẫn xử lý từng tình huống khi quay video giao thông
bằng điện thoại. Đọc mục 0 và 1 trước; các mục sau tra khi cần.

## 0. Tóm tắt

- Hệ thống đổi vị trí xe trong ảnh (pixel) thành vị trí trên mặt đường (mét), rồi tốc độ = quãng đường / thời gian.
- Giao diện chỉ có **3 hệ số cần chỉnh**: **HFOV** (góc nhìn), **góc cúi** (căn đường chân trời), **k** (hệ số bù cuối cùng).
  Các hệ số còn lại đã cố định, nằm trong "Hiện hệ số nâng cao".
- Video tải từ YouTube **không có tốc độ thật**, nên chỉ để demo; muốn đo sai số thì phải tự quay video xe chạy với tốc độ biết trước.

## 1. Ý tưởng chung: từ pixel ra mét

Ảnh chỉ cho biết xe nằm ở đâu trên khung hình và rộng bao nhiêu pixel. Để ra tốc độ ta cần biết xe **cách camera bao xa**,
mà ảnh 2D không cho biết điều đó. Hệ thống dùng một mẹo: **xe thật có kích thước gần như biết trước** (ô tô rộng khoảng 1,74 m).

Ví dụ (ảnh rộng 960 px, HFOV 65°): một ô tô cách camera 20 m chiếm khoảng **65 px**. Ngược lại, nếu thấy một ô tô rộng 65 px
thì suy ra nó cách khoảng 20 m. Biết khoảng cách ở nhiều thời điểm liên tiếp thì biết xe đi được bao nhiêu mét trong bao lâu.

Nhưng "65 px ứng với 20 m" **còn phụ thuộc vào camera**: cùng cảnh đó, camera zoom (HFOV 40°) sẽ thấy ô tô rộng khoảng 115 px.
Vì vậy hệ thống cần biết thêm hai thông số của camera: **HFOV** và **góc cúi**.

## 2. Ba hệ số cần chỉnh

### 2.1 HFOV (góc nhìn ngang)

- **Là gì:** góc mà camera nhìn được theo chiều ngang. Góc rộng (ví dụ 105°) thấy nhiều, mọi vật trông nhỏ; góc hẹp (ví dụ 25°)
  như ống nhòm, thấy ít, vật trông to.
- **Để làm gì:** cho biết một pixel ứng với bao nhiêu độ, từ đó đổi chiều rộng xe (pixel) sang khoảng cách (mét). Công thức:
  tiêu cự tính bằng pixel f = (chiều rộng ảnh / 2) / tan(HFOV / 2); khoảng cách = f × bề rộng thật / bề rộng pixel.
- **Điện thoại thường là bao nhiêu** (xấp xỉ, mỗi hãng một chút): 0,5x ≈ 105°, **1x ≈ 67°**, 2x ≈ 37°, 3x ≈ 25°. Có thể tính:
  HFOV ≈ 2·arctan(17,3 / tiêu cự tương đương 35 mm) (xem tiêu cự này trong thông tin ảnh). Video đã bật chống rung thường bị
  cắt nên hẹp hơn một chút; zoom số làm hẹp thêm.
- **Chỉnh thế nào:** nhập đúng nếu biết. HFOV ảnh hưởng tốc độ gần như 1:1 (tăng HFOV 10% thì tốc độ giảm khoảng 11%).
  Sau mỗi lần đổi HFOV, **phải căn lại góc cúi** (mục 2.2).

### 2.2 Góc cúi (căn đường chân trời)

- **Là gì:** camera chúi xuống bao nhiêu độ so với phương ngang. 0° là nhìn thẳng ngang; cúi càng nhiều thì thấy mặt đường
  càng gần và đường chân trời càng bị đẩy lên cao (ra khỏi khung hình).
- **Để làm gì:** hai đường song song ngoài đời (hai mép đường, vạch kẻ làn) trên ảnh sẽ **hội tụ về một điểm nằm trên đường
  chân trời**. Biết đường chân trời ở đâu thì biết camera cúi bao nhiêu độ.
- **Chỉnh thế nào:** bạn **không cần đoán số độ**. Bấm Start, rồi kéo thanh "Góc cúi" cho **đường nét đứt xanh lơ (CHAN TROI)**
  đi qua điểm mà các làn đường hội tụ ở xa. Nếu đường xanh không hiện, dòng chữ "CHAN TROI nam ngoai khung hinh" cho biết nó
  nằm ở phía trên hay dưới khung hình. Cảnh nào điểm hội tụ nằm ngoài khung thì khó căn bằng mắt; nên chọn đoạn đường thẳng
  mà thấy được đầu đường phía xa.
- **Nhạy:** góc cúi lệch 1° làm tốc độ lệch khoảng 5 - 6%; đường xanh lệch 5 px so với điểm hội tụ làm lệch khoảng 2%.
  Chỉ đúng khi đường phẳng (đường dốc hoặc cong thì điểm hội tụ không còn là đường chân trời).

### 2.3 Hệ số bù k

- **Là gì:** số nhân vào tốc độ cuối cùng (tốc độ hiển thị = tốc độ tính được × k).
- **Để làm gì:** bù các sai lệch còn lại mà bạn không đo được trực tiếp (khung nhận diện rộng hơn thân xe, kích thước xe không
  đúng trung bình...).
- **Chỉnh thế nào:** chỉ chỉnh **sau cùng**, khi có video xe chạy tốc độ biết trước: k = tốc độ thật / tốc độ đo trung bình.
  Không có tốc độ thật thì để k = 1. Nếu phải kéo k ra khỏi khoảng 0,9 - 1,1 thì có hệ số khác (HFOV, góc cúi) đang sai;
  sửa chúng trước, đừng che lỗi bằng k.

## 3. Các hệ số nâng cao (cố định, thường không cần chỉnh)

### 3.1 Bề rộng thật của xe

- **Là gì:** "cây thước" của hệ thống: xe máy 0,71 m, ô tô 1,74 m, bus 2,45 m, tải 2,0 m. Đây là kích thước **trung bình
  theo loại xe**, lấy từ Table 1 của bài báo Tran et al. (2026); hệ thống không đo từng xe.
- **Để làm gì:** bề rộng pixel của xe chia cho bề rộng thật cho biết xe cách camera bao xa (mục 1). Từ nhiều xe, hệ thống
  suy ra độ cao camera (mục 3.2).
- **Sai số:** xe thật rộng hơn hoặc hẹp hơn trung bình thì tốc độ lệch cùng tỉ lệ (sai 10% thì lệch 10%). Khung YOLO thường rộng
  hơn thân xe, nên tốc độ có xu hướng thấp hơn thực tế (khung rộng hơn 8% thì thấp hơn khoảng 7%).
- **Khi nào chỉnh:** chỉ khi có lý do rõ, ví dụ xe máy luôn bị đo thấp hơn các loại khác. Khi đó thử tăng bề rộng xe máy
  (khoảng 0,75 - 0,9 m, đây là gợi ý để thử, chưa kiểm chứng) rồi kiểm tra lại bằng video chuẩn.

### 3.2 Độ cao camera H

- **Là gì:** camera cao bao nhiêu mét so với mặt đường. Mọi khoảng cách tính ra tỉ lệ thuận với H.
- **Cách có:** **tự tính** từ bề rộng xe: mỗi xe đã đo xong cho một giá trị H, hệ thống lấy **trung vị** của các xe gần nhất
  (cần tối thiểu 8 xe). Chưa đủ xe thì dùng giá trị nhập tay (mặc định 7 m). Dòng đầu tab Hệ số cho biết đang dùng loại nào.
- **Khi nào chỉnh:** gần như không. Chỉ tắt chế độ tự động khi bạn đo được độ cao thật của camera.

### 3.3 Vùng đo (cạnh trên "xa" và cạnh dưới "gần")

- **Là gì:** một băng ngang trên khung hình (băng vàng). Hệ thống **chỉ đo xe khi điểm chạm đường của nó nằm trong băng này**.
- **Để làm gì:** xe ở rất xa chỉ rộng vài chục pixel nên sai số rất lớn; xe sát mép dưới thì khung bị cắt. Băng này giữ lại
  đoạn đường mà xe còn đủ lớn và còn nhìn đủ rõ.
- **Tính thế nào:** hai số là phần trăm chiều cao khung hình tính **từ mép dưới**. Hàng ảnh = chiều cao × (1 − phần trăm / 100).
  Ví dụ khung cao 540 px: cạnh trên 40% là hàng 324, cạnh dưới 8% là hàng 497. Giao diện đổi luôn sang mét: dòng
  "Vùng đo cách camera 14 - 28 m" nghĩa là băng vàng bắt đầu cách camera 14 m và kết thúc ở 28 m (dài khoảng 14 m).
- **Kết quả của mỗi xe** là tốc độ trung bình khi xe đi qua băng này, chốt khi xe rời băng (cần tối thiểu 6 mẫu và 0,5 giây).
- **Nên chọn thế nào:** băng **dài từ 10 m trở lên** (ngắn quá thì xe nhanh không đủ mẫu để chốt), cạnh xa không quá khoảng
  30 - 40 m. Băng dài hơn cho kết quả ổn định hơn, nhưng đừng kéo lên quá xa.
- Ngoài vùng đo vẫn có khung xe và ID, nhưng không có tốc độ.

## 4. Quay video bằng điện thoại: làm gì để đo tốt

1. **Vị trí:** chỗ cao khoảng 5 - 8 m (cầu vượt đi bộ, tầng cao), nhìn **dọc theo đường** (xe đi lại gần hoặc ra xa),
   không nhìn ngang. Chọn đoạn đường **thẳng và phẳng**, thấy được đầu đường phía xa để căn đường chân trời.
2. **Cố định:** dùng chân đỡ hoặc kẹp, không cầm tay. Giữ điện thoại **quay ngang**, không nghiêng sang một bên.
3. **Không zoom** (để 1x) và ghi lại mức zoom, vì HFOV phụ thuộc vào đó. Tắt chống rung nếu có thể; khóa phơi sáng và lấy nét.
4. **FPS ổn định** (30 FPS nếu được); dùng file video, không dùng camera trực tiếp, khi cần đo sai số.
5. **Quay thêm clip chuẩn:** một xe (xe bạn hoặc bạn bè) chạy **tốc độ cố định** đọc từ đồng hồ (ví dụ 30, 40, 50 km/h)
   qua cùng vị trí. Cần ít nhất 2 - 3 clip ở các tốc độ khác nhau.
6. **Đặt tên bộ hệ số theo vị trí và mức zoom** (ví dụ "cầu rộng 1x"). Đổi chỗ đặt camera hoặc zoom thì tạo bộ mới.

## 5. Trường hợp của bạn: IP Webcam quay lại màn hình phát YouTube

Khi điện thoại quay màn hình đang phát video giao thông, điện thoại chỉ là "máy chụp lại màn hình". Với hệ thống, ảnh nhận được
chính là video gốc, nên:

- **HFOV và góc cúi phải là của camera gốc** đã quay video YouTube, không phải của điện thoại của bạn. Thường bạn **không biết**
  chúng, nên phải ước lượng. Cảnh quay từ cầu vượt bằng ống kính zoom (xe ở xa vẫn to và dồn sát nhau, như hai ảnh bạn gửi)
  thường có HFOV hẹp hơn điện thoại nhiều; có thể thử 30 - 50° (đây là phỏng đoán, không phải số đo). Góc cúi vẫn căn bằng
  đường chân trời xanh lơ như mục 2.2.
- **Không có tốc độ thật** nên không tính được sai số. Chỉ kiểm tra "có hợp lý không": xe chạy thông thoáng trong đô thị
  thường khoảng 30 - 60 km/h. Nếu hầu hết xe hiện trên 80 hoặc dưới 15 km/h thì tăng HFOV khi tốc độ quá cao, giảm HFOV khi
  quá thấp (nhớ căn lại góc cúi sau mỗi lần đổi). Khi báo cáo, nói rõ HFOV là giả định.
- **Viền đen:** nếu video không lấp đầy khung hình (như viền đen bên trái ở ảnh thứ hai), hệ thống vẫn coi cả chiều rộng ảnh
  là của camera nên có thêm sai lệch. Phóng hoặc lùi điện thoại cho video lấp đầy khung, hoặc dùng chế độ toàn màn hình của trình phát.
- **Chất lượng:** quay lại màn hình làm giảm chất lượng (sọc moiré, chói, nhòe) và camera trực tiếp tính thời gian bằng đồng hồ
  thật nên bị lệch khi mạng hoặc điện thoại giật. Để thời gian đúng, mốc thời gian chỉ chuẩn khi chạy **từ file video**.
- **Cách tốt hơn:** tải video về, đặt vào thư mục `video/` rồi chọn "Video mẫu" (hoặc chạy `evaluate.py`). Hình sắc nét hơn,
  không có moiré, thời gian tính chính xác theo số frame / FPS. IP Webcam chỉ nên dùng khi bạn muốn demo camera trực tiếp.
- Video YouTube thường đã bị cắt cảnh hoặc zoom số, nên giữa các cảnh các hệ số có thể không còn đúng.

## 6. Quy trình chỉnh hệ số

0. Chuẩn bị 2 - 3 video xe chạy tốc độ biết trước (mục 4). Chỉ dùng **một** video để chỉnh; các video còn lại để kiểm tra,
   không chỉnh lại theo chúng.
1. **HFOV:** nhập theo mục 2.1.
2. **Góc cúi:** căn đường chân trời xanh lơ vào điểm hội tụ của đường (mục 2.2).
3. **Vùng đo:** xem dòng "Vùng đo cách camera X - Y m"; băng nên dài từ 10 m. Đối chiếu khoảng cách với thực tế (Google Maps,
   cột đèn cách đều, vạch kẻ đường). Nếu lệch nhiều thì HFOV hoặc góc cúi đang sai.
4. **k:** chạy video chuẩn, k = tốc độ thật / tốc độ đo trung bình (xem "Dòng xe: TB" trong tab Log hoặc báo cáo của `evaluate.py`).
5. **Kiểm tra:** chạy các video còn lại bằng đúng bộ này, **không chỉnh lại**. Nếu sai số lệch theo các chiều khác nhau ở các
   tốc độ khác nhau thì lỗi nằm ở hình học (HFOV, góc cúi), không sửa được bằng k.
6. **Lưu:** bấm "Lưu thành...", đặt tên theo vị trí và zoom, ghi tốc độ thật và tích "Gắn với video". Đừng đánh giá trên chính
   video đã dùng để chỉnh (giao diện và `evaluate.py` sẽ cảnh báo).

## 7. Hệ số nào ảnh hưởng mạnh nhất

Số liệu từ **mô phỏng** (camera cao 7 m, cúi 10°, HFOV 65°, ảnh 960×540, 20 xe, có nhiễu); chỉ cho biết bậc độ lớn.
Ngoài thực tế sai số còn lớn hơn vì có lỗi hệ thống mà mô phỏng không có.

| Bạn nhập sai | Tốc độ bị lệch | Ghi chú |
|---|---|---|
| **Góc cúi sai 3°** (không căn chân trời) | −13% đến +19% | Nhạy nhất. Lệch 1° ≈ 5 - 6% |
| Đường chân trời lệch 5 px / 10 px | ≈ 2% / 4% | Khi đã căn bằng mắt |
| **HFOV sai 10%** (đã căn lại chân trời) | ≈ −11% (HFOV lớn hơn) / +13% (nhỏ hơn) | Gần 1:1 theo tiêu cự |
| **Bề rộng xe sai 10%** | ≈ 10% | Xe máy chiếm đa số thì chỉnh xe máy trước |
| Khung YOLO rộng hơn thân xe 8% | ≈ −7% | Lệch có hệ thống, làm tốc độ thấp |
| **k đổi 10%** | đúng 10% | Hệ số cuối cùng để bù |
| H nhập tay sai 10% (tắt tự động) | ≈ 10% | |
| Vùng đo xa hơn hoặc gần hơn | gần như 0 | Vùng quá ngắn thì không ra kết quả, vùng ở xa thì nhiễu hơn |

## 8. Gặp tình huống này thì làm gì

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Tốc độ thấp hơn thật **đều ở mọi video** | Khung YOLO rộng hơn thân xe, kích thước xe lệch | Tăng k (k = thật / đo) |
| Lệch ít ở tốc độ này, nhiều ở tốc độ kia | Hình học sai | Căn lại chân trời, xem lại HFOV; đừng sửa bằng k |
| Hầu hết xe hiện tốc độ vô lý (quá cao hoặc quá thấp) | HFOV sai | Quá cao: tăng HFOV; quá thấp: giảm HFOV; rồi căn lại góc cúi |
| Đường xanh lơ không hiện | Chân trời nằm ngoài khung hình | Đọc dòng chữ báo "phía trên / dưới"; chọn cảnh thấy được đầu đường |
| Nhiều "quá ít mẫu" trong mục Không đo được | Vùng đo ngắn, xe nhanh, hoặc tracker mất ID | Kéo dài vùng đo (≥ 10 m); tắt "Chạy mượt" |
| Số "H tự động" nhảy lúc mới chạy | Chưa đủ xe | Bình thường; ổn định sau vài chục xe |
| Xe đứng chờ báo 0 km/h | Đúng | Dưới 2 km/h được ghi là 0 |
| Vùng đo "cách camera X - Y m" không giống thực tế | HFOV hoặc góc cúi sai | Quay lại bước 1 - 2 của mục 6 |
| Hai video cùng vị trí cho kết quả khác nhau nhiều | Camera bị xê dịch hoặc đổi zoom | Tạo bộ hệ số mới cho từng cách đặt |

## 9. Video chạy chậm so với camera: vì sao và xử lý

**Không phải thiếu thiết lập nào.** Nguyên nhân: mỗi frame cần chạy nhận diện, bám vết và tính tốc độ. Nếu máy xử lý chậm hơn
FPS của video (ví dụ video 30 FPS mà máy chỉ xử lý 12 FPS) thì có hai cách: để video chạy chậm lại (chính xác nhưng như quay
chậm) hoặc bỏ bớt frame (mượt nhưng ít dữ liệu hơn). Camera trực tiếp tự rớt frame nên lúc nào cũng trông "đúng tốc độ thực".

Dòng trạng thái (cột trái) cho biết tình hình: "**11 FPS (video gốc 30 FPS)**" nghĩa là máy chỉ xử lý 11 trong 30 frame mỗi giây.

| Công tắc "Chạy mượt" | Hành vi | Nên dùng khi |
|---|---|---|
| **Bật** (mặc định) | Xử lý không kịp thì bỏ bớt tối đa 5 frame mỗi vòng, video chạy đúng tốc độ thực. Dòng trạng thái ghi số frame đã bỏ | Demo, xem trực quan |
| **Tắt** | Không bỏ frame nào, video có thể chạy chậm | Đánh giá sai số (tracker ít mất ID, nhiều mẫu hơn) |

Tốc độ đo **vẫn đúng** ở cả hai chế độ, vì thời gian tính theo số thứ tự frame chứ không theo đồng hồ. Chỉ khác ở lượng dữ liệu:
bỏ frame thì mỗi xe ít mẫu hơn nên xe chạy nhanh có thể không đủ mẫu để chốt (đếm vào "Không đo được"). Chế độ phát được ghi
trong file JSON của phiên (`che_do_phat`) cùng số frame đã bỏ (`frame_bo_qua`). Chạy bằng `evaluate.py` luôn xử lý đủ mọi frame.

**Cách làm máy xử lý nhanh hơn:**

1. Xem dòng thiết bị trong cột trái: phải là "**GPU: ...**" (có thêm "FP16" là đã bật tính toán nhanh). Nếu hiện "CPU" thì
   PyTorch chưa nhận GPU, cài lại bản CUDA như trong phần Cài đặt của README.
2. Đóng các ứng dụng nặng khác, cắm điện laptop, bật chế độ hiệu năng cao.
3. Dùng nguồn video có độ phân giải vừa phải (1280×720 là đủ).
4. Nếu vẫn chậm, dùng model YOLOv8 nhỏ hơn khi huấn luyện lại (ví dụ bản `n` hoặc `s`).

## 10. Giới hạn cần nói thẳng khi báo cáo

- Mô phỏng chỉ chứng minh phần toán đúng với camera lý tưởng (sai số khoảng 1% là của mô phỏng, không phải sai số thật).
- Mô hình giả định mặt đường phẳng, camera không xoay ngang, không méo ống kính, và mọi xe cùng loại có cùng bề rộng.
  Bài báo cũng thừa nhận sai số kích thước trong cùng loại xe gây lệch vài phần trăm.
- Khung nhận diện thường rộng hơn thân xe, làm tốc độ thấp có hệ thống; đây là lý do cần hệ số k.
- Chưa dựng 3D bounding box, KLT và Hough như bài báo; góc cúi và HFOV nhập tay thay cho việc tìm điểm triệt tiêu tự động.
- Với video không có tốc độ thật (như video YouTube), HFOV chỉ là giả định nên không thể kết luận về độ chính xác.
