# =====================================================================
# TRACKING XE DÙNG CHUNG: detector YOLO26 + lọc box lồng nhau + tracker theo data/tracking/tracker_chon.yaml
# Dùng cho app speed-monitor chạy thời gian thực (xem src/chay_speed_monitor.py).
#
# Lưu ý:
#  - làm giống hệt BƯỚC 2 notebook 04: detect conf 0.1 @1280 -> locBoxLongNhau -> tracker.update
#  - KHÔNG có ghepTrack (BƯỚC 2b notebook 04): phải đợi 2 s sau khi track mất mới biết có nối hay không
#    -> chạy thời gian thực thì bỏ; notebook 05 đọc tracks CSV đã ghép nên vẫn có
#  - tham số lọc box (nguong_chua, tl_lech_day, nguong_iou_trung) đọc từ tracker_chon.yaml
# =====================================================================
from pathlib import Path

import numpy as np
import yaml


def docTrackerChon(fileYaml):
    # đọc tracker_chon.yaml (notebook 04 BƯỚC 6) -> dict cài đặt (cả phần của ultralytics lẫn phần xử lý thêm)
    caiDat = yaml.safe_load(Path(fileYaml).read_text(encoding="utf-8"))
    if not caiDat or "tracker_type" not in caiDat:
        raise ValueError("File " + str(fileYaml) + " không có tracker_type -> chạy lại BƯỚC 6 notebook 04")
    return caiDat


def timBoxThua(xyxy, conf, lop, nguongChua=0.85, tlLechDay=0.25, nguongIouTrung=0.7):
    # tìm box thừa trong 1 frame: trả về (mảng True = bỏ, conf mới của các box giữ lại)
    #  - box nằm gọn trong box lớn hơn CÙNG lớp và đáy gần trùng (xe máy không người trong xe máy có người, ...)
    #  - box trùng hẳn (IoU cao) với box KHÁC lớp điểm cao hơn (vd 1 xe vừa là car vừa là truck)
    # Lưu ý: copy từ notebook 04, sửa 1 chỗ thì sửa cả 2
    n = len(xyxy)
    conf = np.asarray(conf, dtype=float)
    lop = np.asarray(lop)
    if n < 2:
        return np.zeros(n, dtype=bool), conf.copy()
    x1 = np.maximum(xyxy[:, None, 0], xyxy[None, :, 0])
    y1 = np.maximum(xyxy[:, None, 1], xyxy[None, :, 1])
    x2 = np.minimum(xyxy[:, None, 2], xyxy[None, :, 2])
    y2 = np.minimum(xyxy[:, None, 3], xyxy[None, :, 3])
    giao = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    dienTich = (xyxy[:, 2] - xyxy[:, 0]) * (xyxy[:, 3] - xyxy[:, 1])
    iou = giao / (dienTich[:, None] + dienTich[None, :] - giao + 1e-9)
    tlNamTrong = giao / (dienTich[:, None] + 1e-9)              # [i, j] = phần box i nằm trong box j
    caoJ = (xyxy[:, 3] - xyxy[:, 1])[None, :]
    dayGan = np.abs(xyxy[:, 3][:, None] - xyxy[:, 3][None, :]) < tlLechDay * caoJ
    longNhau = (tlNamTrong >= nguongChua) & (lop[:, None] == lop[None, :]) & dayGan & (dienTich[:, None] < dienTich[None, :])
    trungKhacLop = (iou >= nguongIouTrung) & (lop[:, None] != lop[None, :]) & (conf[:, None] < conf[None, :])
    thua = longNhau | trungKhacLop                              # [i, j] = box i thừa vì đã có box j
    np.fill_diagonal(thua, False)
    confMoi = conf.copy()
    for i, j in zip(*np.where(thua)):
        # box giữ lại lấy điểm cao nhất của box bị bỏ -> box ngoài điểm thấp vẫn đủ điểm tạo track mới
        confMoi[j] = max(confMoi[j], conf[i])
    return thua.any(axis=1), confMoi


class BoTrackXe:
    # detect + lọc + track từng frame. capNhat(frame) -> list (x1, y1, x2, y2, id, conf, tên lớp)
    def __init__(self, fileModel, fileTrackerChon, thietBi=None, kichThuocAnh=1280, nguongConf=0.1):
        import torch
        from ultralytics import YOLO          # nạp muộn: import file này không cần ultralytics

        if not Path(fileModel).exists():
            raise FileNotFoundError("Không thấy model " + str(fileModel) + " (notebook 03 lưu ở model/ trên Drive)")
        self.thietBi = thietBi or ("cuda:0" if torch.cuda.is_available() else "cpu")
        self.model = YOLO(str(fileModel))
        self.tenLop = {int(k): str(v) for k, v in self.model.names.items()}
        self.caiDat = docTrackerChon(fileTrackerChon)
        self.caiDat["device"] = self.thietBi
        self.kichThuocAnh = kichThuocAnh
        self.nguongConf = nguongConf
        self.coLoc = bool(self.caiDat.get("loc_box_long_nhau", False))
        self.reset()

    def reset(self):
        # tạo tracker MỚI (ID đếm lại từ 1) -> gọi khi đổi video / phát lại từ đầu
        from ultralytics.trackers.track import TRACKER_MAP
        from ultralytics.utils import IterableSimpleNamespace
        self.tracker = TRACKER_MAP[self.caiDat["tracker_type"]](args=IterableSimpleNamespace(**self.caiDat))

    def locBoxLongNhau(self, det):
        # det: Boxes numpy (x1, y1, x2, y2, conf, lớp) -> Boxes đã bỏ box thừa
        from ultralytics.engine.results import Boxes
        if len(det) < 2:
            return det
        bo, confMoi = timBoxThua(det.xyxy, det.conf, det.cls,
                                 self.caiDat.get("nguong_chua", 0.85), self.caiDat.get("tl_lech_day", 0.25),
                                 self.caiDat.get("nguong_iou_trung", 0.7))
        duLieu = det.data.copy()
        duLieu[:, 4] = confMoi
        return Boxes(duLieu[~bo], det.orig_shape)

    def capNhat(self, frame):
        ketQua = self.model.predict(frame, imgsz=self.kichThuocAnh, conf=self.nguongConf,
                                    device=self.thietBi, verbose=False)[0]
        det = ketQua.boxes.cpu().numpy()
        if self.coLoc:
            det = self.locBoxLongNhau(det)
        dsTrack = self.tracker.update(det, frame)      # [x1, y1, x2, y2, id, conf, lớp, chỉ số box]
        return [(float(x1), float(y1), float(x2), float(y2), int(idTrack), float(diem), self.tenLop[int(lop)])
                for x1, y1, x2, y2, idTrack, diem, lop, _ in dsTrack]
