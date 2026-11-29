"""Quản lý các bộ hệ số có tên (presets/ten_bo.json) và liên kết video -> bộ hệ số.

Ba khái niệm:
  - mặc định gốc:   CalibParams() trong config.py, không bao giờ đổi
  - mặc định của bạn: calibration.json, tự nạp khi mở chương trình
  - bộ có tên:      presets/<tên>.json, kèm ghi chú (video đã dùng để chỉnh, tốc độ thật, ngày lưu)
"""
import json
import re
from datetime import datetime
from pathlib import Path

from . import config
from .camera_model import CalibParams

DEFAULT_ENTRY = "(Mặc định của bạn)"       # mục đầu danh sách: nạp calibration.json
LINKS_FILE = "_video_links.json"           # {khóa video: tên bộ}; tên file bắt đầu bằng "_" nên không lẫn với bộ hệ số
_IP_LIKE = re.compile(r"^\d{1,3}(\.\d{1,3}){3}(:\d+)?$")


def safe_name(text):
    """Chuẩn hóa tên bộ thành tên file hợp lệ trên Windows. Trả về '' nếu không còn ký tự nào."""
    text = re.sub(r'[\\/:*?"<>|]+', "", str(text or ""))
    text = re.sub(r"\s+", " ", text).strip(" .")
    return text[:60].lstrip("_(")


def source_key(text):
    """Khóa nhận dạng nguồn video: tên file với file video; nguyên văn với webcam, IP và URL."""
    text = str(text or "").strip()
    if not text or text.isdigit() or "://" in text or _IP_LIKE.match(text):
        return text
    return Path(text).name


def same_video_warning(meta, source_text):
    """Cảnh báo khi đánh giá trên chính video đã dùng để chỉnh bộ hệ số (sai số sẽ đẹp giả). None nếu không trùng."""
    tuned = (meta or {}).get("tuned_on")
    if tuned and tuned == source_key(source_text):
        return (f"Video '{tuned}' chính là video đã dùng để chỉnh bộ hệ số này, nên sai số sẽ đẹp hơn "
                "thực tế. Hãy đánh giá trên video khác.")
    return None


class PresetStore:
    def __init__(self, folder=None):
        self.folder = Path(folder or config.PRESET_DIR)

    def _path(self, name):
        return self.folder / f"{name}.json"

    def names(self):
        if not self.folder.exists():
            return []
        return sorted((p.stem for p in self.folder.glob("*.json") if not p.stem.startswith("_")),
                      key=str.lower)

    def save(self, name, params, meta=None):
        """Lưu (hoặc ghi đè) một bộ. Trả về tên đã chuẩn hóa; ValueError nếu tên không hợp lệ."""
        clean = safe_name(name)
        if not clean:
            raise ValueError("Tên bộ hệ số không hợp lệ")
        self.folder.mkdir(parents=True, exist_ok=True)
        info = dict(meta or {})
        info.setdefault("saved_at", datetime.now().isoformat(timespec="seconds"))
        payload = {"params": params.clamped().to_dict(), "meta": info}
        self._path(clean).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return clean

    def load(self, name):
        """(CalibParams, meta) hoặc None nếu bộ không tồn tại / file hỏng."""
        try:
            data = json.loads(self._path(name).read_text(encoding="utf-8"))
            return CalibParams.from_dict(data["params"]), dict(data.get("meta") or {})
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return None

    def delete(self, name):
        path = self._path(name)
        if not path.exists():
            return False
        path.unlink()
        links = {v: n for v, n in self._links().items() if n != name}
        self._write_links(links)
        return True

    # ---------------- liên kết video -> bộ ----------------
    def _links(self):
        try:
            data = json.loads((self.folder / LINKS_FILE).read_text(encoding="utf-8"))
            return {str(k): str(v) for k, v in data.items()}
        except (OSError, ValueError, AttributeError):
            return {}

    def _write_links(self, links):
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / LINKS_FILE).write_text(json.dumps(links, indent=2, ensure_ascii=False),
                                              encoding="utf-8")

    def link_video(self, video_key, name):
        if video_key and name in self.names():
            links = self._links()
            links[video_key] = name
            self._write_links(links)

    def preset_for_video(self, video_key):
        """Tên bộ đã gắn với video này (nếu bộ vẫn còn), ngược lại None."""
        name = self._links().get(video_key)
        return name if name in self.names() else None