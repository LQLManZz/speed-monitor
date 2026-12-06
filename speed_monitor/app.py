"""Cửa sổ duy nhất: cột trái = nguồn, tab Log, tab Hệ số (chỉnh tay); cột phải = video (chiếm phần lớn)."""
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk
from PIL import Image, ImageTk

from . import config
from .camera_model import CalibParams
from .camera_worker import CameraWorker
from .presets import DEFAULT_ENTRY, PresetStore, same_video_warning, source_key

STATE_TEXT = {"idle": "Chưa chạy", "loading": "Đang nạp mô hình...", "stopped": "Đã dừng"}
VIDEO_SUFFIXES = {".mp4", ".avi", ".mov", ".mkv"}
SAMPLE_PLACEHOLDER = "Video mẫu"
CLASS_LABELS = {"motorbike": "Xe máy", "car": "Ô tô", "bus": "Bus", "truck": "Tải"}
DIRECTION_LABELS = {"ra_xa": "đi xa", "lai_gan": "lại gần", "dung": "đứng"}
LOST_LABELS = {"it_mau": "quá ít mẫu trong vùng đo"}
STATE_LABELS = {"thong thoang": "Thông thoáng", "dong": "Đông", "ket": "Kẹt"}
LEFT_PANEL_W = 400
TAB_LOG, TAB_PARAMS = "Log", "Hệ số"

# (khóa, nhãn, nhỏ nhất, lớn nhất, số bước, định dạng, gợi ý)
# 3 hệ số cần chỉnh: hai thông số camera và một hệ số bù cuối cùng
MAIN_SLIDERS = [
    ("pitch_deg", "Góc cúi camera", 0.0, 60.0, 240, "{:.1f}°",
     "kéo cho đường nét đứt xanh lơ (chân trời) khớp điểm hội tụ của đường"),
    ("hfov_deg", "Góc nhìn ngang HFOV", 30.0, 120.0, 90, "{:.0f}°",
     "thông số của camera, điện thoại thường 65 - 75°"),
    ("k", "Hệ số bù k", 0.5, 1.5, 100, "{:.2f}",
     "chỉnh cuối cùng: k = tốc độ thật / tốc độ đo"),
]
# Hệ số nâng cao: giá trị mặc định đã hợp lý, thường không cần đổi
ADVANCED_SLIDERS = [
    ("height_m", "Độ cao camera H (khi nhập tay)", 1.0, 40.0, 390, "{:.1f} m", "tốc độ tỉ lệ thuận với H"),
    ("zone_top_pct", "Vùng đo - cạnh trên (xa)", 0.0, 100.0, 100, "{:.0f}%", "0 = mép dưới khung hình"),
    ("zone_bottom_pct", "Vùng đo - cạnh dưới (gần)", 0.0, 100.0, 100, "{:.0f}%", "xe ở xa nhỏ nên sai số lớn"),
]


class App(ctk.CTk):
    def __init__(self):
        ctk.set_appearance_mode(config.APPEARANCE_MODE)
        super().__init__()
        self.title(config.WINDOW_TITLE)
        self.geometry("1450x820")
        self.minsize(1050, 640)
        self.params = CalibParams.load()
        self.worker = CameraWorker(self.params.copy())
        self._last_frame_id = -1
        self._photo = None
        self._last_log_text = None
        self._sliders = {}
        self._width_entries = {}
        self.store = PresetStore()
        self.current_preset = DEFAULT_ENTRY        # mục đang chọn trong danh sách bộ hệ số
        self._baseline = self.params.copy()        # giá trị đã lưu của mục đang chọn, để biết "đã chỉnh, chưa lưu"
        self._current_meta = {}
        self._last_source_key = None
        self._dialog = None
        self.worker.preset_name = "mac_dinh"

        # Cột 0 = panel trái (cố định), cột 1 = video (giãn hết phần còn lại)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_left_panel()
        self._build_video()
        self._sync_widgets()
        self._refresh_preset_menu()
        self._update_dirty()

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._after_id = self.after(config.UI_REFRESH_MS, self._tick)

    # ---------------- dựng giao diện ----------------
    def _build_left_panel(self):
        left = ctk.CTkFrame(self, width=LEFT_PANEL_W)
        left.grid(row=0, column=0, sticky="ns", padx=(10, 4), pady=10)
        left.grid_propagate(False)                    # giữ đúng bề rộng, không co giãn theo nội dung
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(2, weight=1)           # tab chiếm phần cao còn lại

        self._build_source_row(left)
        self.status_label = ctk.CTkLabel(left, text="Chưa chạy", anchor="w", justify="left",
                                         wraplength=LEFT_PANEL_W - 24)
        self.status_label.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 4))

        self.tabs = ctk.CTkTabview(left)
        self.tabs.grid(row=2, column=0, sticky="nsew", padx=6, pady=(0, 8))
        self.tabs.add(TAB_LOG)
        self.tabs.add(TAB_PARAMS)
        self.log_box = ctk.CTkTextbox(self.tabs.tab(TAB_LOG), wrap="none", font=("Consolas", 12))
        self.log_box.pack(fill="both", expand=True)
        self.log_box.configure(state="disabled")
        self._build_params_tab(self.tabs.tab(TAB_PARAMS))
        for label in (self.info_label, self.preset_note, self.note_label):
            label.grid_remove()

    def _build_source_row(self, parent):
        box = ctk.CTkFrame(parent, fg_color="transparent")
        box.grid(row=0, column=0, sticky="ew", padx=6, pady=(10, 4))
        box.grid_columnconfigure(0, weight=1)

        self.entry = ctk.CTkEntry(
            box, placeholder_text="0 (webcam) | 192.168.x.x | tên file video")
        self.entry.grid(row=0, column=0, columnspan=2, sticky="ew", padx=4, pady=(0, 6))

        videos = sorted(p.name for p in config.VIDEO_DIR.glob("*")
                        if p.suffix.lower() in VIDEO_SUFFIXES) if config.VIDEO_DIR.exists() else []
        self.sample_menu = ctk.CTkOptionMenu(
            box, values=videos or ["(chưa có video)"], command=self._on_pick_sample)
        self.sample_menu.set(SAMPLE_PLACEHOLDER)
        self.sample_menu.grid(row=1, column=0, sticky="ew", padx=4)

        self.button = ctk.CTkButton(box, text="Start", width=90, command=self._toggle)
        self.button.grid(row=1, column=1, padx=4)

        self.smooth_switch = ctk.CTkSwitch(box, text="Chạy mượt (bỏ frame khi máy xử lý chậm)",
                                           command=self._on_smooth)
        if self.worker.smooth_playback:
            self.smooth_switch.select()
        self.smooth_switch.grid(row=2, column=0, columnspan=2, sticky="w", padx=6, pady=(8, 0))

    def _build_video(self):
        box = tk.Frame(self, bg="black")
        box.grid(row=0, column=1, sticky="nsew", padx=(4, 10), pady=10)
        self.video_label = tk.Label(box, bg="black", fg="#9a9a9a", text="Chưa có hình", bd=0)
        self.video_label.place(relx=0.5, rely=0.5, anchor="center")
        box.bind("<Configure>", lambda e: self.worker.set_display_size(e.width, e.height))

    def _build_params_tab(self, tab):
        scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        scroll.grid_columnconfigure(0, weight=1)
        self._scroll = scroll
        row = 0

        bar = ctk.CTkFrame(scroll, fg_color="transparent")
        bar.grid(row=row, column=0, sticky="ew", pady=(0, 4))
        bar.grid_columnconfigure(0, weight=1)
        self.preset_menu = ctk.CTkOptionMenu(bar, values=[DEFAULT_ENTRY], command=self._on_pick_preset)
        self.preset_menu.grid(row=0, column=0, sticky="ew", padx=(4, 4))
        ctk.CTkButton(bar, text="↺ Gốc", width=64, fg_color="gray50",
                      command=self._reset_to_factory).grid(row=0, column=1, padx=(0, 4))
        row += 1
        buttons = ctk.CTkFrame(scroll, fg_color="transparent")
        buttons.grid(row=row, column=0, sticky="ew", pady=(0, 2))
        ctk.CTkButton(buttons, text="Lưu làm mặc định", height=28, width=130,
                      command=self._save_default).grid(row=0, column=0, padx=(4, 4))
        ctk.CTkButton(buttons, text="Lưu thành...", height=28, width=92,
                      command=self._open_save_dialog).grid(row=0, column=1, padx=(0, 4))
        self.delete_btn = ctk.CTkButton(buttons, text="Xóa", height=28, width=50, fg_color="gray50",
                                        command=self._delete_preset)
        self.delete_btn.grid(row=0, column=2)
        row += 1
        self.dirty_label = ctk.CTkLabel(scroll, text="", anchor="w", text_color=("#b26a00", "#ffb74d"))
        self.dirty_label.grid(row=row, column=0, sticky="ew", padx=4)
        row += 1
        self.preset_note = ctk.CTkLabel(scroll, text="", anchor="w", justify="left",
                                        wraplength=LEFT_PANEL_W - 60, text_color=("#b00020", "#ff8a80"))
        self.preset_note.grid(row=row, column=0, sticky="ew", padx=4)
        row += 1
        self.note_label = ctk.CTkLabel(scroll, text="", anchor="w", justify="left",
                                       wraplength=LEFT_PANEL_W - 60)
        self.note_label.grid(row=row, column=0, sticky="ew", padx=4, pady=(0, 6))
        row += 1

        self.info_label = ctk.CTkLabel(scroll, text="", anchor="w", justify="left",
                                       wraplength=LEFT_PANEL_W - 60, font=ctk.CTkFont(weight="bold"))
        self.info_label.grid(row=row, column=0, sticky="ew", padx=4, pady=(0, 8))
        row += 1

        for spec in MAIN_SLIDERS:
            row = self._add_slider(scroll, row, spec)

        self.adv_switch = ctk.CTkSwitch(scroll, text="Hiện hệ số nâng cao (thường không cần chỉnh)",
                                        command=self._toggle_advanced)
        self.adv_switch.grid(row=row, column=0, sticky="w", padx=4, pady=(6, 4))
        row += 1

        self.advanced = ctk.CTkFrame(scroll, fg_color="transparent")
        self.advanced.grid(row=row, column=0, sticky="ew")
        self.advanced.grid_columnconfigure(0, weight=1)
        row += 1
        self._build_advanced(self.advanced)
        self.advanced.grid_remove()                      # mặc định ẩn


    def _build_advanced(self, frame):
        row = 0
        self.auto_switch = ctk.CTkSwitch(frame, text="Tự động độ cao H (từ bề rộng xe)",
                                         command=self._on_auto)
        self.auto_switch.grid(row=row, column=0, sticky="w", padx=4, pady=(0, 6))
        row += 1
        for spec in ADVANCED_SLIDERS:
            row = self._add_slider(frame, row, spec)
        ctk.CTkLabel(frame, text="Bề rộng thật của xe (m) - cố định theo Table 1 của bài báo", anchor="w",
                     font=ctk.CTkFont(weight="bold")).grid(row=row, column=0, sticky="ew", padx=4,
                                                           pady=(4, 2))
        row += 1
        grid = ctk.CTkFrame(frame, fg_color="transparent")
        grid.grid(row=row, column=0, sticky="ew", padx=4)
        for i, name in enumerate(config.VEHICLE_WIDTH_M):
            ctk.CTkLabel(grid, text=CLASS_LABELS.get(name, name), width=60, anchor="w").grid(
                row=i // 2, column=(i % 2) * 2, padx=(0, 4), pady=2)
            entry = ctk.CTkEntry(grid, width=60)
            entry.grid(row=i // 2, column=(i % 2) * 2 + 1, padx=(0, 14), pady=2)
            entry.bind("<Return>", lambda e: self._apply_widths())
            entry.bind("<FocusOut>", lambda e: self._apply_widths())
            self._width_entries[name] = entry

    def _add_slider(self, parent, row, spec):
        key, label, low, high, steps, fmt, hint = spec
        title = ctk.CTkLabel(parent, text="", anchor="w")
        title.grid(row=row, column=0, sticky="ew", padx=4)
        slider = ctk.CTkSlider(parent, from_=low, to=high, number_of_steps=steps,
                               command=lambda v, k=key: self._on_slider(k, v))
        slider.grid(row=row + 1, column=0, sticky="ew", padx=4)
        ctk.CTkLabel(parent, text=hint, anchor="w", justify="left", wraplength=LEFT_PANEL_W - 70,
                     text_color=("#666666", "#aaaaaa"),
                     font=ctk.CTkFont(size=11)).grid(row=row + 2, column=0, sticky="ew", padx=4,
                                                     pady=(0, 8))
        self._lock_wheel(slider)
        self._sliders[key] = (slider, title, label, fmt)
        return row + 3

    def _lock_wheel(self, slider):
        """Chặn lăn chuột làm đổi giá trị thanh trượt (chỉ nhấp hoặc kéo mới đổi); lăn chuột trên thanh
        trượt thì cuộn tab như bình thường."""
        def scroll_units(units):
            self._scroll._parent_canvas.yview_scroll(units, "units")
            return "break"

        slider._canvas.bind("<MouseWheel>", lambda e: scroll_units(-2 if e.delta > 0 else 2))
        slider._canvas.bind("<Button-4>", lambda e: scroll_units(-2))
        slider._canvas.bind("<Button-5>", lambda e: scroll_units(2))

    def _toggle_advanced(self):
        if self.adv_switch.get():
            self.advanced.grid()
        else:
            self.advanced.grid_remove()

    # ---------------- đồng bộ giữa hệ số và giao diện ----------------
    def _sync_widgets(self):
        p = self.params
        for key, (slider, title, label, fmt) in self._sliders.items():
            slider.set(getattr(p, key))
            title.configure(text=f"{label}: {fmt.format(getattr(p, key))}")
        if p.auto_height:
            self.auto_switch.select()
        else:
            self.auto_switch.deselect()
        for name, entry in self._width_entries.items():
            entry.delete(0, "end")
            entry.insert(0, f"{p.widths.get(name, config.VEHICLE_WIDTH_M[name]):g}")
        self.worker.set_params(p)

    def _push(self):
        self.params = self.params.clamped()
        self.worker.set_params(self.params)
        self._update_dirty()

    @staticmethod
    def _set_label(label, text):
        """Đặt nội dung nhãn; nhãn rỗng thì ẩn để không chiếm chỗ."""
        if label.cget("text") != text:
            label.configure(text=text)
        if text:
            label.grid()
        else:
            label.grid_remove()

    def _notify(self, text, ok=False):
        color = ("#1b5e20", "#a5d6a7") if ok else ("#b00020", "#ff8a80")
        self.note_label.configure(text_color=color)
        self._set_label(self.note_label, text)

    def _on_slider(self, key, value):
        setattr(self.params, key, float(value))
        _slider, title, label, fmt = self._sliders[key]
        title.configure(text=f"{label}: {fmt.format(float(value))}")
        self._push()

    def _on_auto(self):
        self.params.auto_height = bool(self.auto_switch.get())
        self._push()

    def _apply_widths(self):
        """Đọc các ô bề rộng xe; trả về False (và báo lỗi) nếu có giá trị không hợp lệ."""
        new = {}
        low, high = config.LIMITS["width_m"]
        for name, entry in self._width_entries.items():
            try:
                value = float(entry.get().replace(",", "."))
                if not low <= value <= high:
                    raise ValueError
                new[name] = value
            except ValueError:
                self._notify(f"Bề rộng xe phải nằm trong {low:g} - {high:g} m")
                return False
        if any(self.params.widths.get(n) != v for n, v in new.items()):
            self.params.widths.update(new)
            self._push()
        return True

    # ---------------- bộ hệ số ----------------
    def _preset_label(self):
        return "mac_dinh" if self.current_preset == DEFAULT_ENTRY else self.current_preset

    def _refresh_preset_menu(self):
        self.preset_menu.configure(values=[DEFAULT_ENTRY] + self.store.names())
        self.preset_menu.set(self.current_preset)
        self.delete_btn.configure(state="disabled" if self.current_preset == DEFAULT_ENTRY else "normal")

    def _update_dirty(self):
        dirty = self.params.clamped() != self._baseline.clamped()
        self.dirty_label.configure(text="● đã chỉnh, chưa lưu" if dirty else "")

    def _load_into_ui(self, params, preset_name, meta=None):
        """Áp dụng một bộ hệ số (tạm thời, chưa ghi đè gì)."""
        self.params = params.copy()
        self._baseline = params.copy()
        self.current_preset = preset_name
        self._current_meta = meta or {}
        self.worker.preset_name = self._preset_label()
        self._refresh_preset_menu()
        self._sync_widgets()
        self._update_dirty()

    def _on_pick_preset(self, name):
        if name == DEFAULT_ENTRY:
            self._load_into_ui(CalibParams.load(), DEFAULT_ENTRY)
            self._notify("Đã nạp mặc định của bạn", ok=True)
            return
        loaded = self.store.load(name)
        if loaded is None:
            self._notify(f"Không đọc được bộ '{name}'")
            self._refresh_preset_menu()
            return
        self._load_into_ui(loaded[0], name, loaded[1])
        self._notify(f"Đã nạp bộ '{name}'", ok=True)

    def _reset_to_factory(self):
        """Đưa các thanh trượt về mặc định gốc của chương trình (không lưu gì)."""
        self.params = CalibParams()
        self._sync_widgets()
        self._update_dirty()
        self._notify("Đã về mặc định gốc (chưa lưu). Chọn lại bộ trong danh sách để hoàn tác.", ok=True)

    def _save_default(self):
        """Ghi hệ số hiện tại làm 'mặc định của bạn' (calibration.json, tự nạp khi mở chương trình)."""
        if not self._apply_widths():
            return
        path = self.params.save()
        if self.current_preset == DEFAULT_ENTRY:
            self._baseline = self.params.copy()
        self._update_dirty()
        self._notify(f"Đã lưu làm mặc định ({path.name})", ok=True)

    def _open_save_dialog(self):
        if self._dialog is not None and self._dialog.winfo_exists():
            self._dialog.focus()
            return
        default = "" if self.current_preset == DEFAULT_ENTRY else self.current_preset
        self._dialog = _SaveDialog(self, default, source_key(self.entry.get()), self._save_preset)

    def _save_preset(self, name, true_speed, link):
        """Lưu hệ số hiện tại thành bộ có tên. Trả về None nếu thành công, ngược lại là thông báo lỗi."""
        if not self._apply_widths():
            return "Bề rộng xe không hợp lệ (xem tab Hệ số)"
        key = source_key(self.entry.get())
        meta = {}
        if key:
            meta["tuned_on"] = key
        if true_speed:
            meta["true_speed_kmh"] = true_speed
        try:
            clean = self.store.save(name, self.params, meta)
        except ValueError as exc:
            return str(exc)
        linked = bool(link and key)
        if linked:
            self.store.link_video(key, clean)
        loaded = self.store.load(clean)
        self._load_into_ui(loaded[0], clean, loaded[1])
        self._notify(f"Đã lưu bộ '{clean}'" + (f" và gắn với video {key}" if linked else ""), ok=True)
        return None

    def _delete_preset(self):
        name = self.current_preset
        if name == DEFAULT_ENTRY:
            return
        if not messagebox.askyesno("Xóa bộ hệ số", f"Xóa bộ '{name}'?", parent=self):
            return
        self.store.delete(name)
        # Giữ nguyên hệ số đang chỉnh (không mất công), chỉ chuyển về mục mặc định của bạn
        self.current_preset = DEFAULT_ENTRY
        self._baseline = CalibParams.load()
        self._current_meta = {}
        self.worker.preset_name = self._preset_label()
        self._refresh_preset_menu()
        self._update_dirty()
        self._notify(f"Đã xóa bộ '{name}'", ok=True)

    def _autoload_for_source(self, text):
        """Chọn video đã gắn với một bộ hệ số thì tự nạp bộ đó (trừ khi đang có chỉnh sửa chưa lưu)."""
        key = source_key(text)
        if not key or key == self._last_source_key:
            return
        self._last_source_key = key
        name = self.store.preset_for_video(key)
        if not name or name == self.current_preset:
            return
        if self.params.clamped() != self._baseline.clamped():
            self._notify(f"Video '{key}' gắn với bộ '{name}', nhưng bạn đang có chỉnh sửa chưa lưu. "
                         "Chọn bộ trong danh sách để nạp.")
            return
        loaded = self.store.load(name)
        if loaded is not None:
            self._load_into_ui(loaded[0], name, loaded[1])
            self._notify(f"Video '{key}': tự nạp bộ '{name}'", ok=True)

    def _update_preset_note(self):
        warning = same_video_warning(self._current_meta, self.entry.get()) \
            if self.current_preset != DEFAULT_ENTRY else None
        self._set_label(self.preset_note, warning or "")

    # ---------------- sự kiện ----------------
    def _on_pick_sample(self, name):
        if name.startswith("("):
            return
        self.entry.delete(0, "end")
        self.entry.insert(0, name)
        self.sample_menu.set(SAMPLE_PLACEHOLDER)
        self._autoload_for_source(name)

    def _on_smooth(self):
        self.worker.smooth_playback = bool(self.smooth_switch.get())

    def _toggle(self):
        if self.worker.is_active:
            self.worker.stop()
            return
        source = self.entry.get().strip()
        if not source:
            self.status_label.configure(text="Hãy nhập nguồn video (file, IP camera hoặc 0).")
            return
        self._autoload_for_source(source)
        self._apply_widths()
        self.worker.start(source)

    def _on_close(self):
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None
        self.worker.stop()
        self.worker.join(3.0)
        self.destroy()

    # ---------------- cập nhật định kỳ ----------------
    def _tick(self):
        self._refresh()
        self._after_id = self.after(config.UI_REFRESH_MS, self._tick)

    def _set_log(self, text):
        """Chỉ cập nhật khi nội dung đổi, và giữ nguyên vị trí cuộn của người dùng."""
        if text == self._last_log_text:
            return
        self._last_log_text = text
        y = self.log_box.yview()[0]
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.insert("1.0", text)
        self.log_box.configure(state="disabled")
        self.log_box.yview_moveto(y)

    def _info_text(self, info):
        if not info:
            return ""
        mode = f"tự động từ {info['votes']} xe" if info["auto"] else \
            f"nhập tay (mới có {info['votes']} xe để tự tính)"
        text = f"H đang dùng: {info['height_m']:.1f} m ({mode})"
        if info.get("zone_range"):
            near, far = info["zone_range"]
            text += f"\nVùng đo cách camera {near:.0f} - {far:.0f} m (dài ≈ {far - near:.0f} m)"
        return text

    def _refresh(self):
        st = self.worker.status
        if st.state == "running":
            text = f"Đang chạy · {st.fps:.0f} FPS · xe trong khung: {st.active}"
            if st.is_file and st.source_fps:
                text = (f"Đang chạy · {st.fps:.0f} FPS (video gốc {st.source_fps:.0f} FPS) · "
                        f"xe trong khung: {st.active}")
                if self.worker.smooth_playback:
                    if st.skipped:
                        text += f"\nĐã bỏ {st.skipped} frame để chạy đúng tốc độ thực"
                elif st.fps < 0.9 * st.source_fps:
                    text += ("\nMáy xử lý chậm hơn video nên video chạy chậm hơn thực tế. "
                             "Bật \"Chạy mượt\" để chạy đúng tốc độ.")
        elif st.state == "error":
            text = f"Lỗi: {st.message}"
        else:
            text = STATE_TEXT.get(st.state, st.state)
        if self.worker.is_stopping:
            text = "Đang dừng..."
        if self.worker.device_text:
            text += f"\n{self.worker.device_text}"
        if st.csv_path:
            text += f"\nCSV: {st.csv_path}"
        self.status_label.configure(text=text)
        self.button.configure(
            text="Stop" if self.worker.is_active and not self.worker.is_stopping else "Start")
        self._set_label(self.info_label, self._info_text(st.info))
        self._update_preset_note()

        if self.worker.frame_id != self._last_frame_id and self.worker.latest_frame is not None:
            self._last_frame_id = self.worker.frame_id
            self._photo = ImageTk.PhotoImage(Image.fromarray(self.worker.latest_frame))
            self.video_label.configure(image=self._photo, text="")

        lines = [f"Đã đo: {st.measured} xe hợp lệ ({st.invalid} bị loại)"]
        if st.flow:
            lines.append(f"Dòng xe: TB {st.flow['mean']:.1f} km/h - "
                         f"{STATE_LABELS.get(st.flow['state'], st.flow['state'])}")
        lines.append("")
        for name, s in st.summary.items():
            lines.append(f"{CLASS_LABELS.get(name, name)}: {s['n']} xe")
            lines.append(f"   TB {s['mean']:.1f} | min {s['min']:.0f} | max {s['max']:.0f} km/h")
        if st.lost:
            lines.append("")
            lines.append("Không đo được:")
            for name, reasons in st.lost.items():
                detail = ", ".join(f"{LOST_LABELS.get(r, r)}: {n}" for r, n in reasons.items())
                lines.append(f"   {CLASS_LABELS.get(name, name)} - {detail}")
        if st.recent:
            lines.append("")
            lines.append("Gần nhất:")
            for r in st.recent:
                lines.append(f"ID {r.track_id} {CLASS_LABELS.get(r.class_name, r.class_name)} "
                             f"{DIRECTION_LABELS.get(r.direction, r.direction)}: "
                             f"{r.speed_kmh:.0f} km/h ({r.transit_s:.1f} s, {r.distance_m:.0f} m)")
        self._set_log("\n".join(lines))



class _SaveDialog(ctk.CTkToplevel):
    """Hộp thoại "Lưu thành...": tên bộ, tốc độ thật khi chỉnh (tùy chọn), có gắn với video đang chọn không."""

    def __init__(self, parent, default_name, video_key, on_ok):
        super().__init__(parent)
        self.title("Lưu thành bộ hệ số")
        self.geometry("400x320")
        self.resizable(False, False)
        self.transient(parent)
        self._on_ok = on_ok
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text="Tên bộ hệ số (ví dụ: cầu rộng ban ngày):", anchor="w").grid(
            row=0, column=0, sticky="ew", padx=16, pady=(16, 2))
        self.name_entry = ctk.CTkEntry(self)
        self.name_entry.grid(row=1, column=0, sticky="ew", padx=16)
        self.name_entry.insert(0, default_name)

        ctk.CTkLabel(self, text="Tốc độ thật khi chỉnh, km/h (không bắt buộc):", anchor="w").grid(
            row=2, column=0, sticky="ew", padx=16, pady=(12, 2))
        self.speed_entry = ctk.CTkEntry(self)
        self.speed_entry.grid(row=3, column=0, sticky="ew", padx=16)

        self.link_var = ctk.BooleanVar(value=bool(video_key))
        text = f"Gắn với video: {video_key}" if video_key else "Gắn với video (chưa chọn video)"
        self.link_check = ctk.CTkCheckBox(self, text=text, variable=self.link_var,
                                          state="normal" if video_key else "disabled")
        self.link_check.grid(row=4, column=0, sticky="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(self, text="Chọn video này lần sau sẽ tự nạp bộ hệ số.", anchor="w",
                     text_color=("#666666", "#aaaaaa"), font=ctk.CTkFont(size=11)).grid(
            row=5, column=0, sticky="ew", padx=16)

        self.error_label = ctk.CTkLabel(self, text="", anchor="w", text_color=("#b00020", "#ff8a80"))
        self.error_label.grid(row=6, column=0, sticky="ew", padx=16, pady=(8, 0))
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid(row=7, column=0, sticky="e", padx=16, pady=12)
        ctk.CTkButton(row, text="Lưu", width=90, command=self._ok).grid(row=0, column=0, padx=(0, 8))
        ctk.CTkButton(row, text="Hủy", width=90, fg_color="gray50", command=self.destroy).grid(row=0, column=1)

        self.name_entry.bind("<Return>", lambda e: self._ok())
        self.after(150, self._grab)

    def _grab(self):
        try:
            self.lift()
            self.grab_set()
            self.name_entry.focus()
        except tk.TclError:
            pass

    def _ok(self):
        raw = self.speed_entry.get().strip().replace(",", ".")
        speed = None
        if raw:
            try:
                speed = float(raw)
            except ValueError:
                speed = 0.0
            if speed <= 0:
                self.error_label.configure(text="Tốc độ thật phải là số lớn hơn 0")
                return
        error = self._on_ok(self.name_entry.get(), speed, bool(self.link_var.get()))
        if error:
            self.error_label.configure(text=error)
            return
        self.destroy()