# =====================================================================
# CHẠY APP SPEED-MONITOR (references/speed-monitor) VỚI DETECTOR + TRACKER CỦA DỰ ÁN
# Không sửa code speed-monitor: chỉ thay lớp Detector (YOLOv8 + ByteTrack) bằng YOLO26s + BoT-SORT + lọc box
# (src/tracking_xe.py), phần tính tốc độ / giao diện / ghi CSV giữ nguyên.
#
# Cách chạy (từ thư mục gốc dự án):
#   python src/chay_speed_monitor.py                                   -> mở giao diện
#   python src/chay_speed_monitor.py --source IMG_0170.mp4 --true-speed 40   -> dòng lệnh (evaluate.py của speed-monitor)
#   thêm --thiet-bi cpu để ép chạy CPU ; --du-an <thư mục> nếu Drive không nằm ở G:/My Drive
#
# Lưu ý:
#  - model + tracker_chon.yaml đọc từ Drive (Drive for Desktop), video ở data/test/videos hiện sẵn trong danh sách "Video mẫu"
#  - tên lớp: model của mình là "motorcycle", speed-monitor tra bề rộng xe theo "motorbike" -> đổi tên ở đây,
#    nếu không xe máy không góp vào tự tính độ cao camera H
#  - KHÔNG có bước ghép track và vùng mặt đường như notebook 05 -> box ma trên vỉa hè vẫn được đo (ra ~0 km/h)
#  - hệ số camera (góc cúi, HFOV, k) chỉnh trong tab "Hệ số"; notebook 05 có lưu bộ hệ số tự tính cho từng video
#    ở data/toc_do/he_so/*.json -> chép vào references/speed-monitor/presets/ là chọn được trong app
#  - app tự dùng GPU nếu PyTorch nhận CUDA, không thì CPU (rất chậm ở 1280)
# =====================================================================
import argparse
import sys
from pathlib import Path

thuMucGoc = Path(__file__).resolve().parent.parent
thuMucSpeedMonitor = thuMucGoc / "references" / "speed-monitor"
doiTenLop = {"motorcycle": "motorbike"}        # tên lớp model -> tên speed-monitor dùng để tra bề rộng xe
beRongThem = {"bicycle": 0.6}                  # speed-monitor chưa có bề rộng xe đạp (mét)
xuLyNguyenAnh = True                           # True: không thu nhỏ về 960 px như speed-monitor (detector train @1280)

thamSo = argparse.ArgumentParser(add_help=False)
thamSo.add_argument("--thiet-bi", default=None, help="cpu / cuda:0 (mặc định tự chọn)")
thamSo.add_argument("--du-an", default="G:/My Drive/Object-Detection-Vehicle-Trajectory",
                    help="thư mục dự án trên Drive (có model/ và data/)")
thamSoRieng, conLai = thamSo.parse_known_args()

thuMucDuAn = Path(thamSoRieng.du_an)
fileModel = thuMucDuAn / "model" / "yolo26s_1280.pt"
fileTrackerChon = thuMucDuAn / "data" / "tracking" / "tracker_chon.yaml"
for canCo in [thuMucSpeedMonitor / "speed_monitor", fileModel, fileTrackerChon]:
    if not canCo.exists():
        sys.exit("Chưa có " + str(canCo))

sys.path.insert(0, str(thuMucSpeedMonitor))
sys.path.insert(0, str(thuMucGoc / "src"))
from speed_monitor import config as cauHinhSM      # noqa: E402
from speed_monitor import processor               # noqa: E402
from tracking_xe import BoTrackXe                  # noqa: E402

cauHinhSM.VIDEO_DIR = thuMucDuAn / "data" / "test" / "videos"
cauHinhSM.VEHICLE_WIDTH_M.update(beRongThem)
if xuLyNguyenAnh:
    cauHinhSM.PROCESS_WIDTH = 100000
if thamSoRieng.thiet_bi:
    cauHinhSM.DEVICE = thamSoRieng.thiet_bi


class DetectorXe:
    # giả làm processor.Detector của speed-monitor: cùng tên hàm detect / reset, trả list processor.Detection
    def __init__(self):
        self.boTrack = BoTrackXe(fileModel, fileTrackerChon, thietBi=cauHinhSM.DEVICE)
        self.device = self.boTrack.thietBi
        self.device_text = ("GPU " if self.device.startswith("cuda") else "CPU ") + "| YOLO26s + " \
            + self.boTrack.caiDat["tracker_type"] + (" + lọc box" if self.boTrack.coLoc else "")
        print("[DetectorXe]", self.device_text, "| lớp:", self.boTrack.tenLop)

    def reset(self):
        self.boTrack.reset()

    def detect(self, frame):
        dsXe = []
        for x1, y1, x2, y2, idTrack, _diem, tenLop in self.boTrack.capNhat(frame):
            dsXe.append(processor.Detection(idTrack, doiTenLop.get(tenLop, tenLop),
                                            (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1))
        return dsXe


# SpeedPipeline nạp Detector bằng "from .processor import Detector" lúc tạo -> thay ở đây là đủ
processor.Detector = DetectorXe

if __name__ == "__main__":
    if any(a in ("--source", "--list-presets") or a.startswith("--source=") for a in conLai):
        import evaluate                           # evaluate.py của speed-monitor, tham số giữ nguyên
        evaluate.main(conLai)
    else:
        from speed_monitor.app import App
        App().mainloop()
