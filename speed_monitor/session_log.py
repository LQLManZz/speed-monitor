"""File JSON tóm tắt một phiên chạy (cùng tên với file CSV, đuôi .json).

CSV ghi từng xe (nhiều dòng). JSON chỉ ghi những thứ quan trọng và ít bản ghi:
  - nguồn video, thời gian, tên bộ hệ số và toàn bộ hệ số lúc bắt đầu;
  - các LẦN ĐỔI THÔNG SỐ giữa phiên (chỉ ghi khi giá trị đã yên `settle_s` giây, để một lần kéo thanh trượt
    không sinh hàng trăm bản ghi);
  - thống kê cuối phiên: theo loại xe, dòng xe, xe không đo được, (nếu biết tốc độ thật) sai số.
File được ghi lại mỗi khi có thay đổi và lúc kết thúc, qua file tạm rồi đổi tên, nên không bao giờ bị hỏng nửa chừng.
"""
import json
import os
import time
from datetime import datetime
from pathlib import Path

from .camera_model import CalibParams
from .speed_estimator import error_stats

SETTLE_S = 1.0
_SCALARS = ("hfov_deg", "pitch_deg", "height_m", "auto_height", "k", "zone_top_pct", "zone_bottom_pct")


def _now_iso():
    return datetime.now().isoformat(timespec="seconds")


def _round(value):
    return round(value, 3) if isinstance(value, float) else value


def diff_params(old, new):
    """Các hệ số khác nhau giữa hai bộ: {tên: {"tu": giá trị cũ, "sang": giá trị mới}}."""
    out = {}
    for key in _SCALARS:
        a, b = getattr(old, key), getattr(new, key)
        if a != b:
            out[key] = {"tu": _round(a), "sang": _round(b)}
    for name in sorted(set(old.widths) | set(new.widths)):
        a, b = old.widths.get(name), new.widths.get(name)
        if a != b:
            out[f"be_rong_{name}_m"] = {"tu": _round(a), "sang": _round(b)}
    return out


def build_summary(pipeline, true_speed_kmh=None):
    """Thống kê cuối phiên từ một SpeedPipeline."""
    stats, info = pipeline.stats, pipeline.info()
    out = {
        "so_xe_hop_le": stats.total,
        "so_xe_bi_loai": stats.invalid,
        "theo_loai_xe": {name: {"so_xe": s["n"], "tb_kmh": round(s["mean"], 2),
                                "min_kmh": round(s["min"], 1), "max_kmh": round(s["max"], 1)}
                         for name, s in stats.summary().items()},
        "dong_xe": None,
        "khong_do_duoc": {name: dict(reasons) for name, reasons in stats.lost.items()},
        "do_cao_camera": {"gia_tri_m": round(info["height_m"], 2), "tu_dong": info["auto"],
                          "so_xe_de_tinh": info["votes"]},
    }
    flow = stats.flow()
    if flow:
        out["dong_xe"] = {"so_xe": flow["n"], "tb_kmh": round(flow["mean"], 2), "tinh_trang": flow["state"]}
    if info.get("zone_range"):
        out["vung_do_cach_camera_m"] = [round(info["zone_range"][0], 1), round(info["zone_range"][1], 1)]
    if true_speed_kmh:
        err = error_stats(pipeline.records, true_speed_kmh)["v"]
        out["sai_so_so_voi_toc_do_that"] = None if err is None else {
            "toc_do_that_kmh": true_speed_kmh, "so_xe": err["n"],
            "lech_tb_kmh": round(err["bias"], 2), "sai_so_tuyet_doi_tb_kmh": round(err["mean_abs"], 2),
            "sai_so_phan_tram": round(err["mean_pct"], 2), "trung_vi_kmh": round(err["median_abs"], 2)}
    return out


class SessionLog:
    def __init__(self, path, source="", csv_name="", preset_name="", params=None, extra=None,
                 settle_s=SETTLE_S, now=None):
        self.path = Path(path)
        self.settle_s = settle_s
        params = (params or CalibParams()).clamped()
        self._logged = (params, preset_name)          # trạng thái đã ghi vào file
        self._pending = None                          # (hệ số, tên bộ, lúc bắt đầu đổi) chờ yên
        self._doc = {
            "phien": {"bat_dau": _now_iso(), "ket_thuc": None, "trang_thai": "dang_chay",
                      "nguon_video": source, "csv": csv_name, "bo_he_so": preset_name},
            "he_so_ban_dau": params.to_dict(),
            "thay_doi_thong_so": [],
            "ket_qua": None,
        }
        if extra:
            self._doc["phien"].update(extra)
        self._write()

    # ---------------- theo dõi thay đổi ----------------
    def observe(self, params, preset_name, video_t, now=None):
        """Gọi mỗi frame. Trả về True nếu vừa ghi một lần đổi thông số."""
        now = time.monotonic() if now is None else now
        params = params.clamped()
        if (params, preset_name) == self._logged:
            self._pending = None                      # đã quay về giá trị cũ: không phải thay đổi
            return False
        if self._pending is None or (self._pending[0], self._pending[1]) != (params, preset_name):
            self._pending = (params, preset_name, now)   # còn đang đổi: bắt đầu đếm lại
            return False
        if now - self._pending[2] < self.settle_s:
            return False
        self._commit(params, preset_name, video_t)
        return True

    def _commit(self, params, preset_name, video_t):
        old_params, old_preset = self._logged
        entry = {"thoi_diem_video_s": round(video_t, 2), "luc": _now_iso(),
                 "thay_doi": diff_params(old_params, params)}
        if preset_name != old_preset:
            entry["bo_he_so"] = {"tu": old_preset, "sang": preset_name}
        self._doc["thay_doi_thong_so"].append(entry)
        self._doc["phien"]["bo_he_so"] = preset_name
        self._logged = (params, preset_name)
        self._pending = None
        self._write()

    # ---------------- kết thúc ----------------
    def finish(self, summary, status="het_video", video_t=0.0):
        """Chốt phiên: ghi nốt thay đổi đang chờ (vì phiên đã kết thúc nên coi là đã yên) và thống kê cuối."""
        if self._pending is not None:
            params, preset_name, _since = self._pending
            self._commit(params, preset_name, video_t)
        self._doc["phien"]["ket_thuc"] = _now_iso()
        self._doc["phien"]["trang_thai"] = status
        self._doc["ket_qua"] = summary
        self._write()

    def _write(self):
        """Ghi qua file tạm rồi đổi tên: file thật luôn là JSON hợp lệ dù chương trình bị tắt giữa chừng."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        tmp.write_text(json.dumps(self._doc, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self.path)