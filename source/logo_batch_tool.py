from __future__ import annotations

import json
import hashlib
import io
import stat
import uuid
import os
import shutil
import subprocess
import sys
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from PIL import Image, ImageOps, ImageTk

APP_NAME = "33 Works Logo 批次加圖工具"
APP_VERSION = "3.2.0"
DONATE_URL = "https://payment.ecpay.com.tw/QuickCollect/PayData?UV8kunudvpag0i8o5BpVheak%2blji826yhTg%2f3%2bI2iDo%3d"
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}

LINE_OFFICIAL_ID = "@791gqyyp"
LINE_APP_URL = "line://ti/p/@791gqyyp"
LINE_WEB_URL = "https://lin.ee/Vyx52S4"
LINE_SUPPORT_TEXT = "免費工具｜功能回饋與更新通知"
HELP_URL_ZH = "https://github.com/dw5000tw-33/33works-logo-batch-tool/blob/main/docs/%E4%BD%BF%E7%94%A8%E8%AA%AA%E6%98%8E.md"
HELP_URL_EN = "https://github.com/dw5000tw-33/33works-logo-batch-tool/blob/main/docs/USER_GUIDE_EN.md"
POSITION_LABELS = {
    "top_left": "左上",
    "top_center": "上中",
    "top_right": "右上",
    "center_left": "左中",
    "center": "置中",
    "center_right": "右中",
    "bottom_left": "左下",
    "bottom_center": "下中",
    "bottom_right": "右下",
}
OUTPUT_FORMATS = {
    "keep": "保持原格式",
    "png": "全部輸出 PNG",
    "jpg": "全部輸出 JPG",
    "webp": "全部輸出 WEBP",
}

TRANSLATIONS = {
    "en": {
        "使用說明": "User Guide", "開啟專案": "Open Project", "儲存專案": "Save Project",
        "新增 Logo": "Add Logo", "選擇圖片資料夾": "Choose Image Folder", "圖片清單與預覽": "Images & Preview",
        "點選要單獨調整的圖片": "Select images to adjust individually", "上一張": "Previous", "下一張": "Next",
        "資料夾掃描結果": "Folder Scan", "操作步驟（可隨時返回修改）": "Workflow (you can return anytime)",
        "② 微調": "② Adjust", "③ 輸出": "③ Export", "1. 選擇 Logo": "1. Select Logo",
        "移除選取 Logo": "Remove Selected Logo", "目前選擇會套用到整批": "Current selection applies to the whole batch",
        "2. 選擇基準位置": "2. Base Position", "先選九宮格基準位置，再到『位置微調』用滑桿或直接拖曳 Logo。": "Choose a 9-grid base position, then fine-tune with sliders or drag the logo directly.",
        "下一步：位置微調 →": "Next: Adjust →", "調整與即時預覽": "Adjust & Live Preview",
        "Logo 大小（圖片寬度 %）": "Logo size (% of image width)", "邊距（圖片短邊 %）": "Margin (% of short side)",
        "Logo 不透明度（%）": "Logo opacity (%)", "自由微調位置（也可直接拖曳預覽中的 Logo）": "Fine-tune position (or drag the logo directly in preview)",
        "水平位移（圖片寬度 %）← 左／右 →": "Horizontal offset (% of width) ← Left / Right →",
        "垂直位移（圖片高度 %）↑ 上／下 ↓": "Vertical offset (% of height) ↑ Up / Down ↓", "位置歸零": "Reset Position",
        "目前這張使用單張例外設定": "Use per-image override for this image", "儲存單張": "Save Image", "還原整批": "Restore Batch",
        "複製設定": "Copy Settings", "貼到選取": "Paste to Selected", "下一步：輸出與存檔 →": "Next: Export →",
        "輸出設定": "Export Settings", "批次名稱": "Batch Name", "輸出格式": "Output Format", "輸出位置": "Output Folder",
        "選擇資料夾": "Choose Folder", "尚未選擇": "Not selected", "執行輸出": "Export",
        "確認並批次輸出全部圖片": "Export All Images", "只重做目前這張": "Re-export Current Image", "重新預覽": "Refresh Preview",
        "開啟輸出資料夾": "Open Output Folder", "新批次使用唯一資料夾；單張重做只更新本次確認的完成圖。": "Each batch uses a new folder; re-export updates only a confirmed result from that batch.",
        "免費工具｜功能回饋與更新通知": "Free Tool | Feedback & Updates",
        "本工具免費公開使用。若您希望改善功能、回報問題或收到新版通知，歡迎加入 33 Works AD 廣告管理助手。": "This tool is free to use. For feedback, feature requests, or update notices, join the 33 Works AD assistant on LINE.",
        "LINE 官方：": "LINE Official: ", "直接加入 LINE": "Add LINE", "複製 ID": "Copy ID",
        "若這個工具幫上忙，也可自由支持後續維護與更新。": "If this tool helps, you can optionally support future maintenance and updates.",
        "💚 前往綠界支持": "💚 Support via ECPay",
        "左上":"Top Left","上中":"Top Center","右上":"Top Right","左中":"Center Left","置中":"Center","右中":"Center Right","左下":"Bottom Left","下中":"Bottom Center","右下":"Bottom Right",
        "保持原格式":"Keep Original Format","全部輸出 PNG":"Export All as PNG","全部輸出 JPG":"Export All as JPG","全部輸出 WEBP":"Export All as WebP",
        "中文":"中文","EN":"EN"
    }
}


def app_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


BASE_DIR = app_base_dir()
LOGO_DIR = BASE_DIR / "logos"
ASSET_DIR = BASE_DIR / "assets"
APP_ICON_FILE = ASSET_DIR / "app_logo.png"
SETTINGS_FILE = BASE_DIR / "settings.json"
LOGO_DIR.mkdir(parents=True, exist_ok=True)



class UnsafePath(ValueError):
    """Path that cannot be safely classified; refuse rather than follow it."""


def checked_path(value: Path | str, kind: str, *, allow_missing: bool = False) -> Path:
    raw = os.fspath(value)
    path = Path(raw)
    if not raw or not path.is_absolute() or raw.startswith(("\\\\", "//")):
        raise UnsafePath(f"拒絕 UNC、裝置或非絕對路徑 / Refused UNC, device or relative path: {raw}")
    if os.name == "nt":
        import ctypes
        if len(path.drive) != 2 or path.drive[1] != ":" or ctypes.windll.kernel32.GetDriveTypeW(path.anchor) not in (2, 3):
            raise UnsafePath(f"無法確認為本機磁碟 / Not a verified local disk: {raw}")
    for part in path.parts[1:]:
        stem = part.split(".")[0].upper()
        reserved = stem in {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} or stem in {f"{p}{n}" for p in ("COM", "LPT") for n in "123456789¹²³"}
        if part in (".", "..") or part.endswith((" ", ".")) or any(c in part for c in '<>:"|?*') or reserved:
            raise UnsafePath(f"拒絕含不明別名或保留字的路徑 / Refused ambiguous or reserved path: {raw}")
    chain = [*reversed(path.parents), path]
    for i, entry in enumerate(chain):
        try:
            st = entry.lstat()
        except FileNotFoundError:
            if allow_missing and i == len(chain) - 1:
                # Parent already checked; canonicalize it to catch 8.3 aliases.
                return entry.parent.resolve(strict=True) / entry.name
            raise UnsafePath(f"路徑不存在 / Path does not exist: {entry}")
        except OSError as exc:
            raise UnsafePath(f"路徑無法確認 / Cannot classify path: {entry}: {exc}") from exc
        if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
            raise UnsafePath(f"拒絕連結或 reparse point / Refused link or reparse point: {entry}")
        expected = "dir" if i < len(chain) - 1 else kind
        if expected == "dir" and not stat.S_ISDIR(st.st_mode):
            raise UnsafePath(f"不是一般資料夾 / Not an ordinary directory: {entry}")
        if expected == "file" and not stat.S_ISREG(st.st_mode):
            raise UnsafePath(f"不是一般檔案 / Not a regular file: {entry}")
        if expected == "file" and st.st_nlink != 1:
            raise UnsafePath(f"拒絕硬連結 / Refused hard-linked file: {entry}")
    try:
        return path.resolve(strict=True)
    except OSError as exc:
        raise UnsafePath(f"路徑無法正規化 / Cannot resolve path: {path}") from exc


def unrelated_paths(source: Path, output: Path) -> None:
    if source == output or source in output.parents or output in source.parents:
        raise UnsafePath(f"來源與輸出不得相同或互為祖先／子孫 / Source and output must be disjoint:\n{source}\n{output}")


def directory_identity(path: Path) -> tuple[int, int]:
    st = checked_path(path, "dir").lstat()
    if not st.st_ino:
        raise UnsafePath(f"無法確認目錄識別 / Directory identity unavailable: {path}")
    return st.st_dev, st.st_ino


def file_identity(path: Path) -> tuple[int, int, int, str]:
    safe = checked_path(path, "file")
    st = safe.lstat()
    if not st.st_ino:
        raise UnsafePath(f"無法確認檔案識別 / File identity unavailable: {path}")
    def identity(s):
        return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_nlink
    with safe.open("rb") as fp:
        if identity(os.fstat(fp.fileno())) != identity(st):
            raise UnsafePath(f"檔案已變更 / File changed: {path}")
        digest = hashlib.file_digest(fp, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else hashlib.sha256(fp.read()).hexdigest()
        if identity(os.fstat(fp.fileno())) != identity(st):
            raise UnsafePath(f"讀取中檔案已變更 / File changed while reading: {path}")
    if identity(checked_path(safe, "file").lstat()) != identity(st):
        raise UnsafePath(f"檔案已變更 / File changed: {path}")
    return st.st_dev, st.st_ino, st.st_size, digest


@dataclass
class ImageInfo:
    path: Path
    width: int
    height: int
    fmt: str

    @property
    def orientation(self) -> str:
        ratio = self.width / self.height if self.height else 1
        if 0.95 <= ratio <= 1.05:
            return "正方形"
        return "橫式" if self.width > self.height else "直式"


class LogoBatchTool(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1440x900")
        self.minsize(1100, 720)
        # 啟動時直接最大化，確保預覽、操作區與下方免費／斗內說明完整可見。
        try:
            self.state("zoomed")
        except tk.TclError:
            self.attributes("-zoomed", True)
        self.after(120, self._ensure_maximized)
        self.configure(bg="#eff3f8")
        self._apply_theme()

        self.source_folder: Optional[Path] = None
        self.output_parent: Optional[Path] = None
        self.image_infos: list[ImageInfo] = []
        self.preview_index = 0
        self.selected_logo_path: Optional[Path] = None
        self.preview_photo: Optional[ImageTk.PhotoImage] = None
        self.app_header_photo: Optional[ImageTk.PhotoImage] = None
        self.logo_thumbnail_refs: list[ImageTk.PhotoImage] = []
        self.image_overrides: dict[str, dict[str, float | str]] = {}
        self.settings_clipboard: Optional[dict[str, float | str]] = None
        self.global_settings: dict[str, float | str] = {
            "position": "bottom_center", "logo_size": 18.0, "margin": 2.5, "opacity": 100.0,
            "offset_x": 0.0, "offset_y": 0.0, "logo_path": ""
        }
        self._loading_image_settings = False
        self.last_output_dir: Optional[Path] = None
        self._batch_outputs: dict[str, tuple[Path, tuple[int, int, int, str]]] = {}
        self._batch_context = None
        self.language = "zh"
        try:
            if SETTINGS_FILE.exists():
                _pref = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                self.language = str(_pref.get("language", "zh"))
                if self.language not in {"zh", "en"}:
                    self.language = "zh"
        except Exception:
            self.language = "zh"

        self.position_var = tk.StringVar(value="bottom_center")
        self.logo_size_var = tk.DoubleVar(value=18.0)
        self.margin_var = tk.DoubleVar(value=2.5)
        self.opacity_var = tk.DoubleVar(value=100.0)
        self.offset_x_var = tk.DoubleVar(value=0.0)
        self.offset_y_var = tk.DoubleVar(value=0.0)
        self._preview_image_origin = (0, 0)
        self._preview_scale = 1.0
        self._preview_logo_bbox: Optional[tuple[int, int, int, int]] = None
        self._drag_start: Optional[tuple[int, int, float, float]] = None
        self.output_name_var = tk.StringVar(value="批次圖片")
        self.output_format_var = tk.StringVar(value="keep")
        self.scan_summary_var = tk.StringVar(value="尚未選擇圖片資料夾")
        self.current_image_var = tk.StringVar(value="尚未載入圖片")
        self.logo_name_var = tk.StringVar(value="尚未選擇 Logo")
        self.naming_preview_var = tk.StringVar(value="輸出檔名預覽：批次圖片_01.png")
        self.status_var = tk.StringVar(value="準備就緒")
        self.single_override_var = tk.BooleanVar(value=False)
        self.override_status_var = tk.StringVar(value="目前使用整批共用設定")

        self._build_ui()
        self._load_settings()
        self._refresh_logo_library()
        self._bind_live_updates()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _ensure_maximized(self) -> None:
        try:
            self.state("zoomed")
        except tk.TclError:
            try:
                self.attributes("-zoomed", True)
            except tk.TclError:
                pass

    def _apply_theme(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        self.option_add("*Font", ("Microsoft JhengHei", 10))
        style.configure("TFrame", background="#eff3f8")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("TLabel", background="#eff3f8", foreground="#17324d")
        style.configure("Header.TLabel", background="#0c3d78", foreground="#ffffff", font=("Microsoft JhengHei", 17, "bold"))
        style.configure("SubHeader.TLabel", background="#0c3d78", foreground="#f4c15d", font=("Microsoft JhengHei", 11, "bold"))
        style.configure("TLabelframe", background="#ffffff", borderwidth=1, relief="solid")
        style.configure("TLabelframe.Label", background="#ffffff", foreground="#17324d", font=("Microsoft JhengHei", 10, "bold"))
        style.configure("Toolbar.TButton", padding=(12, 8), font=("Microsoft JhengHei", 10, "bold"))
        style.configure("Primary.TButton", padding=(12, 10), font=("Microsoft JhengHei", 11, "bold"))
        style.configure("Accent.TButton", padding=(12, 10), font=("Microsoft JhengHei", 11, "bold"))
        style.configure("TNotebook", background="#eff3f8", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(16, 8), font=("Microsoft JhengHei", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#0c3d78"), ("!selected", "#e7edf5")], foreground=[("selected", "#ffffff"), ("!selected", "#17324d")])
        style.configure("Horizontal.TScale", background="#ffffff")
        style.configure("TCheckbutton", background="#ffffff", foreground="#17324d")
        style.configure("TRadiobutton", background="#ffffff", foreground="#17324d")
        style.configure("TCombobox", padding=4)

    def _t(self, text: str) -> str:
        if self.language == "en":
            return TRANSLATIONS.get("en", {}).get(text, text)
        return text

    def _format_label(self, key: str) -> str:
        return self._t(OUTPUT_FORMATS[key])

    def _position_label(self, key: str) -> str:
        return self._t(POSITION_LABELS[key])

    def toggle_language(self) -> None:
        self.language = "en" if self.language == "zh" else "zh"
        self._save_settings()
        for child in list(self.winfo_children()):
            child.destroy()
        self._build_ui()
        self._refresh_logo_library()
        self._sync_list_selection()
        self.update_current_image_label()
        self.update_naming_preview()
        self.render_preview()

    def open_line_official(self) -> None:
        """Prefer opening the installed LINE app; fall back to the official add-friend page."""
        try:
            if sys.platform.startswith("win"):
                os.startfile(LINE_APP_URL)  # type: ignore[attr-defined]
                self.status_var.set("已開啟 LINE 官方帳號")
                return
            if webbrowser.open(LINE_APP_URL):
                self.status_var.set("已開啟 LINE 官方帳號")
                return
        except Exception:
            pass
        try:
            webbrowser.open_new_tab(LINE_WEB_URL)
            self.status_var.set("已開啟 LINE 官方加入頁")
        except Exception:
            self.copy_line_id()
            messagebox.showinfo(
                "加入 LINE 官方",
                f"目前無法直接開啟 LINE，已複製官方 ID：{LINE_OFFICIAL_ID}\n\n請在 LINE 搜尋並加入。",
            )

    def copy_line_id(self) -> None:
        try:
            self.clipboard_clear()
            self.clipboard_append(LINE_OFFICIAL_ID)
            self.status_var.set(f"已複製 LINE ID：{LINE_OFFICIAL_ID}")
        except tk.TclError:
            messagebox.showinfo("LINE ID", f"請手動加入 LINE 官方：{LINE_OFFICIAL_ID}")

    def open_help_file(self) -> None:
        """Open the current GitHub guide, with the bundled guide as an offline fallback."""
        help_path = BASE_DIR / "使用說明.txt"
        try:
            if webbrowser.open_new_tab(HELP_URL_EN if self.language == "en" else HELP_URL_ZH):
                self.status_var.set("已開啟 GitHub 使用說明")
                return
        except Exception:
            pass
        if not help_path.exists():
            messagebox.showinfo("使用說明", f"目前無法開啟線上說明。\n\n{HELP_URL_EN if self.language == 'en' else HELP_URL_ZH}")
            return
        try:
            if sys.platform.startswith("win"):
                os.startfile(str(help_path))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.run(["open", str(help_path)], check=False)
            else:
                subprocess.run(["xdg-open", str(help_path)], check=False)
            self.status_var.set("已開啟本機使用說明")
        except Exception as exc:
            messagebox.showerror("無法開啟使用說明", str(exc))

    def open_donate_page(self) -> None:
        try:
            webbrowser.open_new_tab(DONATE_URL)
            self.status_var.set("已在瀏覽器開啟綠界支持頁面")
        except Exception as exc:
            messagebox.showerror("無法開啟綠界", f"請手動開啟：\n{DONATE_URL}\n\n{exc}")

    def remove_selected_logo(self) -> None:
        if not self.selected_logo_path:
            messagebox.showinfo("尚未選擇 Logo", "請先在 Logo 清單中選擇要移除的 Logo。")
            return
        target = self.selected_logo_path
        if not target.exists():
            self.selected_logo_path = None
            self.logo_name_var.set("尚未選擇 Logo")
            self._refresh_logo_library()
            self.render_preview()
            return
        if not messagebox.askyesno(
            "確認移除 Logo",
            f"確定要從工具的 Logo 清單移除這個檔案嗎？\n\n{target.name}\n\n只會刪除工具內保存的副本，不會刪除你原本匯入位置的檔案。",
        ):
            return
        try:
            target.unlink()
        except Exception as exc:
            messagebox.showerror("移除失敗", str(exc))
            return
        removed = str(target.resolve())
        if str(self.global_settings.get("logo_path", "")) == removed:
            self.global_settings["logo_path"] = ""
        for settings in self.image_overrides.values():
            if str(settings.get("logo_path", "")) == removed:
                settings["logo_path"] = str(self.global_settings.get("logo_path", ""))
        self.selected_logo_path = None
        self.logo_name_var.set("尚未選擇 Logo")
        self._refresh_logo_library()
        self.render_preview()
        self.status_var.set(f"已移除 Logo：{target.name}")

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg="#0c3d78", padx=14, pady=10)
        header.pack(fill="x")

        if APP_ICON_FILE.exists():
            try:
                with Image.open(APP_ICON_FILE) as icon_img:
                    icon_img = icon_img.convert("RGBA")
                    icon_img.thumbnail((42, 42), Image.Resampling.LANCZOS)
                    self.app_header_photo = ImageTk.PhotoImage(icon_img)
                tk.Label(header, image=self.app_header_photo, bg="#0c3d78").pack(side="left", padx=(0, 10))
                try:
                    self.iconphoto(True, self.app_header_photo)
                except tk.TclError:
                    pass
            except Exception:
                pass

        title_wrap = tk.Frame(header, bg="#0c3d78")
        title_wrap.pack(side="left")
        ttk.Label(title_wrap, text=APP_NAME, style="Header.TLabel").pack(anchor="w")
        ttk.Label(title_wrap, text=f"v{APP_VERSION}", style="SubHeader.TLabel").pack(anchor="w", pady=(2, 0))
        header_actions = tk.Frame(header, bg="#0c3d78")
        header_actions.pack(side="right")
        ttk.Button(header_actions, text=self._t("使用說明"), command=self.open_help_file, style="Toolbar.TButton").pack(side="right", padx=(8, 0))
        ttk.Button(header_actions, text=("EN" if self.language == "zh" else "中文"), command=self.toggle_language, style="Toolbar.TButton").pack(side="right")

        toolbar = ttk.Frame(self, padding=(12, 10, 12, 6), style="TFrame")
        toolbar.pack(fill="x")
        left_btns = ttk.Frame(toolbar)
        left_btns.pack(side="left")
        ttk.Button(left_btns, text=self._t("開啟專案"), command=self.open_project, style="Toolbar.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(left_btns, text=self._t("儲存專案"), command=self.save_project, style="Toolbar.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(left_btns, text=self._t("新增 Logo"), command=self.import_logo, style="Toolbar.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(left_btns, text=self._t("選擇圖片資料夾"), command=self.select_source_folder, style="Toolbar.TButton").pack(side="left")

        main = ttk.Panedwindow(self, orient="horizontal")
        main.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        left = ttk.Frame(main, padding=8, style="Card.TFrame")
        right = ttk.Frame(main, padding=8, style="Card.TFrame")
        main.add(left, weight=3)
        main.add(right, weight=2)

        preview_group = ttk.LabelFrame(left, text=self._t("圖片清單與預覽"), padding=10)
        preview_group.pack(fill="both", expand=True)
        preview_pane = ttk.Panedwindow(preview_group, orient="horizontal")
        preview_pane.pack(fill="both", expand=True)
        list_frame = ttk.Frame(preview_pane, padding=(0, 0, 8, 0), style="Card.TFrame")
        canvas_frame = ttk.Frame(preview_pane, style="Card.TFrame")
        preview_pane.add(list_frame, weight=1)
        preview_pane.add(canvas_frame, weight=4)
        ttk.Label(list_frame, text=self._t("點選要單獨調整的圖片")).pack(anchor="w")
        image_scroll = ttk.Scrollbar(list_frame, orient="vertical")
        self.image_listbox = tk.Listbox(
            list_frame, width=30, exportselection=False, selectmode="extended",
            yscrollcommand=image_scroll.set, bg="#ffffff", fg="#17324d",
            selectbackground="#dbe8ff", selectforeground="#0c3d78",
            highlightthickness=1, highlightbackground="#c8d5e6", relief="flat"
        )
        image_scroll.config(command=self.image_listbox.yview)
        self.image_listbox.pack(side="left", fill="both", expand=True, pady=(6, 0))
        image_scroll.pack(side="right", fill="y", pady=(6, 0))
        self.image_listbox.bind("<<ListboxSelect>>", self._on_image_list_select)

        self.preview_canvas = tk.Canvas(canvas_frame, bg="#f6f9fc", highlightthickness=1, highlightbackground="#c8d5e6")
        self.preview_canvas.pack(fill="both", expand=True)
        self.preview_canvas.bind("<Configure>", lambda _e: self.render_preview())
        self.preview_canvas.bind("<ButtonPress-1>", self._on_preview_press)
        self.preview_canvas.bind("<B1-Motion>", self._on_preview_drag)
        self.preview_canvas.bind("<ButtonRelease-1>", self._on_preview_release)

        nav = ttk.Frame(left, padding=(0, 8, 0, 0), style="Card.TFrame")
        nav.pack(fill="x")
        ttk.Button(nav, text=self._t("上一張"), command=self.previous_image).pack(side="left")
        ttk.Button(nav, text=self._t("下一張"), command=self.next_image).pack(side="left", padx=6)
        ttk.Label(nav, textvariable=self.current_image_var).pack(side="left", padx=12)

        scan_group = ttk.LabelFrame(left, text=self._t("資料夾掃描結果"), padding=8)
        scan_group.pack(fill="x", pady=(8, 0))
        ttk.Label(scan_group, textvariable=self.scan_summary_var, justify="left", wraplength=700).pack(anchor="w")

        tabs_header = ttk.Frame(right, style="Card.TFrame")
        tabs_header.pack(fill="x", pady=(0, 6))
        ttk.Label(tabs_header, text=self._t("操作步驟（可隨時返回修改）"), font=("Microsoft JhengHei", 11, "bold"), background="#ffffff").pack(side="left")

        self.control_notebook = ttk.Notebook(right)
        self.control_notebook.pack(fill="both", expand=True)
        self.logo_tab = ttk.Frame(self.control_notebook, padding=10, style="Card.TFrame")
        self.adjust_tab = ttk.Frame(self.control_notebook, padding=10, style="Card.TFrame")
        self.output_tab = ttk.Frame(self.control_notebook, padding=10, style="Card.TFrame")
        self.control_notebook.add(self.logo_tab, text="① Logo")
        self.control_notebook.add(self.adjust_tab, text=self._t("② 微調"))
        self.control_notebook.add(self.output_tab, text=self._t("③ 輸出"))

        logo_group = ttk.LabelFrame(self.logo_tab, text=self._t("1. 選擇 Logo"), padding=8)
        logo_group.pack(fill="x")
        logo_header = ttk.Frame(logo_group, style="Card.TFrame")
        logo_header.pack(fill="x")
        ttk.Label(logo_header, textvariable=self.logo_name_var).pack(side="left", anchor="w")
        self.remove_logo_button = ttk.Button(logo_header, text=self._t("移除選取 Logo"), command=self.remove_selected_logo)
        self.remove_logo_button.pack(side="right")
        self.logo_scope_var = tk.StringVar(value=self._t("目前選擇會套用到整批"))
        ttk.Label(logo_group, textvariable=self.logo_scope_var, foreground="#8a5b00", background="#ffffff").pack(anchor="w", pady=(4, 0))
        self.logo_canvas = tk.Canvas(logo_group, height=150, bg="#ffffff", highlightthickness=1, highlightbackground="#d7e1ed")
        self.logo_canvas.pack(fill="x", pady=(6, 0))
        self.logo_inner = ttk.Frame(self.logo_canvas, style="Card.TFrame")
        self.logo_scroll = ttk.Scrollbar(logo_group, orient="horizontal", command=self.logo_canvas.xview)
        self.logo_canvas.configure(xscrollcommand=self.logo_scroll.set)
        self.logo_scroll.pack(fill="x")
        self.logo_canvas.create_window((0, 0), window=self.logo_inner, anchor="nw")
        self.logo_inner.bind("<Configure>", lambda _e: self.logo_canvas.configure(scrollregion=self.logo_canvas.bbox("all")))

        pos_group = ttk.LabelFrame(self.logo_tab, text=self._t("2. 選擇基準位置"), padding=8)
        pos_group.pack(fill="x", pady=(10, 0))
        pos_grid = ttk.Frame(pos_group, style="Card.TFrame")
        pos_grid.pack()
        positions = [
            ["top_left", "top_center", "top_right"],
            ["center_left", "center", "center_right"],
            ["bottom_left", "bottom_center", "bottom_right"],
        ]
        for r, row_keys in enumerate(positions):
            for c, key in enumerate(row_keys):
                ttk.Radiobutton(
                    pos_grid, text=self._position_label(key), value=key,
                    variable=self.position_var, command=self.render_preview, width=8,
                ).grid(row=r, column=c, padx=5, pady=5)

        ttk.Label(
            self.logo_tab,
            text=self._t("先選九宮格基準位置，再到『位置微調』用滑桿或直接拖曳 Logo。"),
            foreground="#356aa0", wraplength=440, justify="left", background="#ffffff"
        ).pack(anchor="w", pady=(12, 6))
        ttk.Button(self.logo_tab, text=self._t("下一步：位置微調 →"), command=lambda: self.control_notebook.select(self.adjust_tab)).pack(anchor="e", pady=(4, 0))

        adjust_group = ttk.LabelFrame(self.adjust_tab, text=self._t("調整與即時預覽"), padding=10)
        adjust_group.pack(fill="both", expand=True)
        self._add_slider(adjust_group, self._t("Logo 大小（圖片寬度 %）"), self.logo_size_var, 5, 50)
        self._add_slider(adjust_group, self._t("邊距（圖片短邊 %）"), self.margin_var, 0, 15)
        self._add_slider(adjust_group, self._t("Logo 不透明度（%）"), self.opacity_var, 10, 100)
        ttk.Separator(adjust_group).pack(fill="x", pady=8)
        ttk.Label(adjust_group, text=self._t("自由微調位置（也可直接拖曳預覽中的 Logo）"), foreground="#176b2c", background="#ffffff").pack(anchor="w")
        self._add_slider(adjust_group, self._t("水平位移（圖片寬度 %）← 左／右 →"), self.offset_x_var, -50, 50)
        self._add_slider(adjust_group, self._t("垂直位移（圖片高度 %）↑ 上／下 ↓"), self.offset_y_var, -50, 50)
        ttk.Button(adjust_group, text=self._t("位置歸零"), command=self.reset_offsets).pack(anchor="w", pady=(5, 0))
        ttk.Separator(adjust_group).pack(fill="x", pady=8)
        ttk.Checkbutton(adjust_group, text=self._t("目前這張使用單張例外設定"), variable=self.single_override_var, command=self.toggle_single_override).pack(anchor="w")
        ttk.Label(adjust_group, textvariable=self.override_status_var, background="#ffffff").pack(anchor="w", pady=(3, 0))
        quick_actions = ttk.Frame(adjust_group, style="Card.TFrame")
        quick_actions.pack(fill="x", pady=(8, 0))
        for col in range(4):
            quick_actions.columnconfigure(col, weight=1)
        ttk.Button(quick_actions, text=self._t("儲存單張"), command=self.save_current_override).grid(row=0, column=0, sticky="ew", padx=(0, 3))
        ttk.Button(quick_actions, text=self._t("還原整批"), command=self.clear_current_override).grid(row=0, column=1, sticky="ew", padx=3)
        ttk.Button(quick_actions, text=self._t("複製設定"), command=self.copy_current_settings).grid(row=0, column=2, sticky="ew", padx=3)
        ttk.Button(quick_actions, text=self._t("貼到選取"), command=self.paste_settings_to_selected).grid(row=0, column=3, sticky="ew", padx=(3, 0))
        ttk.Button(adjust_group, text=self._t("下一步：輸出與存檔 →"), command=self._show_output_tab).pack(anchor="e", pady=(18, 0))

        output_group = ttk.LabelFrame(self.output_tab, text=self._t("輸出設定"), padding=10)
        output_group.pack(fill="x")

        row = ttk.Frame(output_group, style="Card.TFrame")
        row.pack(fill="x", pady=5)
        ttk.Label(row, text=self._t("批次名稱"), width=12, background="#ffffff").pack(side="left")
        ttk.Entry(row, textvariable=self.output_name_var).pack(side="left", fill="x", expand=True)

        row = ttk.Frame(output_group, style="Card.TFrame")
        row.pack(fill="x", pady=5)
        ttk.Label(row, text=self._t("輸出格式"), width=12, background="#ffffff").pack(side="left")
        fmt_combo = ttk.Combobox(row, state="readonly", values=[self._format_label(k) for k in OUTPUT_FORMATS], width=20)
        fmt_combo.pack(side="left", fill="x", expand=True)
        fmt_combo.current(0)
        fmt_combo.bind("<<ComboboxSelected>>", lambda _e: self._on_format_combo(fmt_combo))
        self.format_combo = fmt_combo

        row = ttk.Frame(output_group, style="Card.TFrame")
        row.pack(fill="x", pady=5)
        ttk.Label(row, text=self._t("輸出位置"), width=12, background="#ffffff").pack(side="left")
        ttk.Button(row, text=self._t("選擇資料夾"), command=self.select_output_parent).pack(side="left")
        self.output_path_label = ttk.Label(row, text=self._t("尚未選擇"), background="#ffffff")
        self.output_path_label.pack(side="left", padx=8, fill="x", expand=True)

        ttk.Label(output_group, textvariable=self.naming_preview_var, wraplength=460, background="#ffffff").pack(anchor="w", pady=(10, 0))

        action_group = ttk.LabelFrame(self.output_tab, text=self._t("執行輸出"), padding=10)
        action_group.pack(fill="x", pady=(12, 0))
        ttk.Button(action_group, text=self._t("確認並批次輸出全部圖片"), command=self.batch_process, style="Accent.TButton").pack(fill="x", ipady=7)
        action_row = ttk.Frame(action_group, style="Card.TFrame")
        action_row.pack(fill="x", pady=(8, 0))
        ttk.Button(action_row, text=self._t("只重做目前這張"), command=self.process_current_image).pack(side="left", fill="x", expand=True)
        ttk.Button(action_row, text=self._t("重新預覽"), command=self.render_preview).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(action_row, text=self._t("開啟輸出資料夾"), command=self.open_output_folder).pack(side="left", fill="x", expand=True)

        ttk.Label(self.output_tab, text=self._t("新批次使用唯一資料夾；單張重做只更新本次確認的完成圖。"), foreground="#176b2c", wraplength=460, background="#ffffff").pack(anchor="w", pady=(12, 0))

        support_group = ttk.LabelFrame(self.output_tab, text=self._t(LINE_SUPPORT_TEXT), padding=10)
        support_group.pack(fill="x", pady=(12, 0))
        ttk.Label(support_group, text=self._t("本工具免費公開使用。若您希望改善功能、回報問題或收到新版通知，歡迎加入 33 Works AD 廣告管理助手。"), wraplength=460, justify="left", background="#ffffff").pack(anchor="w")
        line_row = ttk.Frame(support_group, style="Card.TFrame")
        line_row.pack(fill="x", pady=(8, 2))
        ttk.Label(line_row, text=f"{self._t('LINE 官方：')}{LINE_OFFICIAL_ID}", font=("Microsoft JhengHei", 10, "bold"), background="#ffffff").pack(side="left")
        ttk.Button(line_row, text=self._t("直接加入 LINE"), command=self.open_line_official).pack(side="right")
        ttk.Button(line_row, text=self._t("複製 ID"), command=self.copy_line_id).pack(side="right", padx=(0, 6))
        donate_row = ttk.Frame(support_group, style="Card.TFrame")
        donate_row.pack(fill="x", pady=(2, 0))
        ttk.Label(donate_row, text=self._t("若這個工具幫上忙，也可自由支持後續維護與更新。"), background="#ffffff").pack(side="left")
        donate_link = tk.Label(donate_row, text=self._t("💚 前往綠界支持"), fg="#087f23", bg="#ffffff", cursor="hand2", font=("Microsoft JhengHei", 10, "bold", "underline"))
        donate_link.pack(side="left", padx=8)
        donate_link.bind("<Button-1>", lambda _e: self.open_donate_page())

        info_bar = ttk.Frame(self, padding=(12, 4, 12, 8), style="TFrame")
        info_bar.pack(fill="x", side="bottom")
        ttk.Label(info_bar, text="33 Works", font=("Microsoft JhengHei", 10, "bold"), background="#eff3f8").pack(side="left")
        ttk.Label(info_bar, textvariable=self.status_var, background="#eff3f8").pack(side="right")

    def _show_output_tab(self) -> None:
        self.control_notebook.select(self.output_tab)
        try:
            self.control_notebook.focus_set()
        except tk.TclError:
            pass

    def _add_slider(self, parent: ttk.Widget, label: str, variable: tk.DoubleVar, minimum: float, maximum: float) -> None:
        frame = ttk.Frame(parent)
        frame.pack(fill="x", pady=3)
        ttk.Label(frame, text=label).pack(anchor="w")
        value_label = ttk.Label(frame, width=8)
        value_label.pack(side="right")

        def on_change(_value: str) -> None:
            value_label.config(text=f"{variable.get():.1f}")
            self.render_preview()

        scale = ttk.Scale(frame, variable=variable, from_=minimum, to=maximum, command=on_change)
        scale.pack(side="left", fill="x", expand=True)
        value_label.config(text=f"{variable.get():.1f}")

    def _bind_live_updates(self) -> None:
        self.output_name_var.trace_add("write", lambda *_: self.update_naming_preview())
        self.output_format_var.trace_add("write", lambda *_: self.update_naming_preview())

    def _load_settings(self) -> None:
        if not SETTINGS_FILE.exists():
            return
        try:
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            self.position_var.set(data.get("position", "bottom_center"))
            self.logo_size_var.set(float(data.get("logo_size", 18.0)))
            self.margin_var.set(float(data.get("margin", 2.5)))
            self.opacity_var.set(float(data.get("opacity", 100.0)))
            self.offset_x_var.set(float(data.get("offset_x", 0.0)))
            self.offset_y_var.set(float(data.get("offset_y", 0.0)))
            self.output_name_var.set(data.get("output_name", "批次圖片"))
            self.global_settings = {
                "position": data.get("position", "bottom_center"),
                "logo_size": float(data.get("logo_size", 18.0)),
                "margin": float(data.get("margin", 2.5)),
                "opacity": float(data.get("opacity", 100.0)),
                "offset_x": float(data.get("offset_x", 0.0)),
                "offset_y": float(data.get("offset_y", 0.0)),
                "logo_path": str(data.get("logo_path", "")),
            }
            fmt = data.get("output_format", "keep")
            if fmt in OUTPUT_FORMATS:
                self.output_format_var.set(fmt)
                self.format_combo.set(self._format_label(fmt))
            saved_logo = str(data.get("logo_path", ""))
            if saved_logo:
                self.selected_logo_path = Path(saved_logo)
                self.logo_name_var.set(f"已選擇：{self.selected_logo_path.stem}")
        except Exception:
            pass

    def _save_settings(self) -> None:
        data = {
            "position": self.position_var.get(),
            "logo_size": self.logo_size_var.get(),
            "margin": self.margin_var.get(),
            "opacity": self.opacity_var.get(),
            "offset_x": self.offset_x_var.get(),
            "offset_y": self.offset_y_var.get(),
            "output_name": self.output_name_var.get(),
            "output_format": self.output_format_var.get(),
            "logo_path": str(self.global_settings.get("logo_path", "")),
            "language": self.language,
        }
        try:
            SETTINGS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass

    def _on_close(self) -> None:
        self._save_settings()
        self.destroy()

    def _on_format_combo(self, combo: ttk.Combobox) -> None:
        selected = combo.get()
        for key, value in OUTPUT_FORMATS.items():
            if self._t(value) == selected:
                self.output_format_var.set(key)
                break

    def select_source_folder(self) -> None:
        folder = filedialog.askdirectory(title="選擇待處理圖片資料夾")
        if not folder:
            return
        self.source_folder = Path(folder)
        self.scan_source_folder()

    def scan_source_folder(self) -> None:
        assert self.source_folder is not None
        self.last_output_dir = None
        self._batch_outputs.clear()
        self._batch_context = None
        try:
            self.source_folder = checked_path(self.source_folder, "dir")
        except Exception as exc:
            self.image_infos = []
            self.image_listbox.delete(0, tk.END)
            self.status_var.set(f"掃描停止 / Scan blocked: {exc}")
            messagebox.showerror("不安全的來源 / Unsafe source", str(exc))
            return
        infos: list[ImageInfo] = []
        failed = 0
        for path in sorted(self.source_folder.iterdir(), key=lambda p: p.name.lower()):
            if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue
            try:
                path = checked_path(path, "file")
                if path.parent != self.source_folder:
                    raise UnsafePath("來源圖片不在已選資料夾 / Image is outside selected source.")
                with Image.open(path) as img:
                    img = ImageOps.exif_transpose(img)
                    infos.append(ImageInfo(path, img.width, img.height, (img.format or path.suffix[1:]).upper()))
            except UnsafePath as exc:
                self.image_infos = []
                self.image_listbox.delete(0, tk.END)
                self.status_var.set(f"掃描停止 / Scan blocked: {exc}")
                self.scan_summary_var.set(str(exc))
                messagebox.showerror("不安全的來源 / Unsafe source", str(exc))
                return
            except Exception:
                failed += 1

        self.image_infos = infos
        self.preview_index = 0
        self.image_overrides.clear()
        self.image_listbox.delete(0, tk.END)
        for idx, info in enumerate(infos, start=1):
            self.image_listbox.insert(tk.END, f"{idx:02d}  {info.path.name}")
        if infos:
            self.image_listbox.selection_set(0)
        if not infos:
            self.scan_summary_var.set("資料夾內沒有找到可處理的圖片。")
            self.current_image_var.set("尚未載入圖片")
            self.render_preview()
            return

        sizes: dict[tuple[int, int], int] = {}
        orientations: dict[str, int] = {}
        formats: dict[str, int] = {}
        for info in infos:
            sizes[(info.width, info.height)] = sizes.get((info.width, info.height), 0) + 1
            orientations[info.orientation] = orientations.get(info.orientation, 0) + 1
            formats[info.fmt] = formats.get(info.fmt, 0) + 1

        top_sizes = sorted(sizes.items(), key=lambda x: x[1], reverse=True)[:4]
        size_text = "、".join(f"{w}×{h}（{count}張）" for (w, h), count in top_sizes)
        orientation_text = "、".join(f"{k}{v}張" for k, v in orientations.items())
        format_text = "、".join(f"{k}{v}張" for k, v in formats.items())
        unusual = len(sizes) > 4 or (max(max(w, h) for w, h in sizes) / max(1, min(min(w, h) for w, h in sizes)) > 3)
        note = "偵測到尺寸差異較多，建議切換數張預覽確認。" if unusual else "這批圖片尺寸分布集中，可使用同一組比例設定。"
        self.scan_summary_var.set(
            f"共 {len(infos)} 張；格式：{format_text}；方向：{orientation_text}\n"
            f"主要尺寸：{size_text}。{note}" + (f" 另有 {failed} 張讀取失敗。" if failed else "")
        )
        self._load_current_image_settings()
        self.update_current_image_label()
        self.update_naming_preview()
        self.render_preview()

    def import_logo(self) -> None:
        file_path = filedialog.askopenfilename(
            title="選擇 Logo 圖片",
            filetypes=[("圖片檔", "*.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff")],
        )
        if not file_path:
            return
        source = Path(file_path)
        try:
            with Image.open(source) as img:
                img.verify()
        except Exception as exc:
            messagebox.showerror("Logo 無法讀取", str(exc))
            return

        display_name = simpledialog.askstring("Logo 名稱", "請輸入這個 Logo 的顯示名稱：", initialvalue=source.stem)
        if not display_name:
            return
        safe_name = "".join(ch for ch in display_name if ch not in '<>:"/\\|?*').strip() or source.stem
        destination = LOGO_DIR / f"{safe_name}{source.suffix.lower()}"
        counter = 2
        while destination.exists():
            destination = LOGO_DIR / f"{safe_name}_{counter}{source.suffix.lower()}"
            counter += 1
        shutil.copy2(source, destination)
        self._refresh_logo_library()
        self.select_logo(destination)

    def _refresh_logo_library(self) -> None:
        for child in self.logo_inner.winfo_children():
            child.destroy()
        self.logo_thumbnail_refs.clear()
        logos = sorted([p for p in LOGO_DIR.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS], key=lambda p: p.name.lower())
        if not logos:
            ttk.Label(self.logo_inner, text="尚未加入 Logo，請按右上角「新增 Logo」。").pack(padx=10, pady=30)
            return
        for path in logos:
            frame = ttk.Frame(self.logo_inner, padding=4)
            frame.pack(side="left")
            try:
                with Image.open(path) as img:
                    thumb = img.convert("RGBA")
                    checker = Image.new("RGBA", (110, 80), (235, 235, 235, 255))
                    thumb.thumbnail((100, 70), Image.Resampling.LANCZOS)
                    x = (110 - thumb.width) // 2
                    y = (80 - thumb.height) // 2
                    checker.alpha_composite(thumb, (x, y))
                    photo = ImageTk.PhotoImage(checker.convert("RGB"))
                    self.logo_thumbnail_refs.append(photo)
                    btn = ttk.Button(frame, image=photo, command=lambda p=path: self.select_logo(p))
                    btn.pack()
                    ttk.Label(frame, text=path.stem[:16], width=16, anchor="center").pack()
            except Exception:
                ttk.Label(frame, text=f"無法預覽\n{path.name}").pack()

    def select_logo(self, path: Path) -> None:
        self.selected_logo_path = path
        self.logo_name_var.set(f"已選擇：{path.stem}")
        key = self._current_key()
        if self.single_override_var.get() and key:
            settings = self.image_overrides.get(key, self._settings_from_controls())
            settings["logo_path"] = str(path)
            self.image_overrides[key] = settings
            self.override_status_var.set(f"這張使用例外 Logo：{path.stem}")
            self.logo_scope_var.set("目前選擇只套用到這一張")
            self._mark_override_in_list()
        else:
            self.global_settings["logo_path"] = str(path)
            self.logo_scope_var.set("目前選擇會套用到整批")
        self.render_preview()

    def select_output_parent(self) -> None:
        folder = filedialog.askdirectory(title="選擇輸出母資料夾")
        if not folder:
            return
        self.output_parent = Path(folder)
        self.output_path_label.config(text=str(self.output_parent))
        self.update_naming_preview()

    def previous_image(self) -> None:
        if not self.image_infos:
            return
        self.preview_index = (self.preview_index - 1) % len(self.image_infos)
        self._sync_list_selection()
        self._load_current_image_settings()
        self.update_current_image_label()
        self.render_preview()

    def next_image(self) -> None:
        if not self.image_infos:
            return
        self.preview_index = (self.preview_index + 1) % len(self.image_infos)
        self._sync_list_selection()
        self._load_current_image_settings()
        self.update_current_image_label()
        self.render_preview()

    def _on_image_list_select(self, _event=None) -> None:
        selection = self.image_listbox.curselection()
        if not selection or not self.image_infos:
            return
        self.preview_index = selection[0]
        self._load_current_image_settings()
        self.update_current_image_label()
        self.render_preview()

    def _sync_list_selection(self) -> None:
        if not self.image_infos:
            return
        self.image_listbox.selection_clear(0, tk.END)
        self.image_listbox.selection_set(self.preview_index)
        self.image_listbox.see(self.preview_index)

    def _current_key(self) -> Optional[str]:
        if not self.image_infos:
            return None
        return str(self.image_infos[self.preview_index].path.resolve())

    def _settings_from_controls(self) -> dict[str, float | str]:
        return {
            "position": self.position_var.get(),
            "logo_size": float(self.logo_size_var.get()),
            "margin": float(self.margin_var.get()),
            "opacity": float(self.opacity_var.get()),
            "offset_x": float(self.offset_x_var.get()),
            "offset_y": float(self.offset_y_var.get()),
            "logo_path": str(self.selected_logo_path or ""),
        }

    def _set_controls(self, settings: dict[str, float | str]) -> None:
        self._loading_image_settings = True
        try:
            self.position_var.set(str(settings["position"]))
            self.logo_size_var.set(float(settings["logo_size"]))
            self.margin_var.set(float(settings["margin"]))
            self.opacity_var.set(float(settings["opacity"]))
            self.offset_x_var.set(float(settings.get("offset_x", 0.0)))
            self.offset_y_var.set(float(settings.get("offset_y", 0.0)))
            logo_path = str(settings.get("logo_path", ""))
            self.selected_logo_path = Path(logo_path) if logo_path else None
            self.logo_name_var.set(f"已選擇：{self.selected_logo_path.stem}" if self.selected_logo_path else "尚未選擇 Logo")
        finally:
            self._loading_image_settings = False

    def _load_current_image_settings(self) -> None:
        key = self._current_key()
        if key and key in self.image_overrides:
            self.single_override_var.set(True)
            self._set_controls(self.image_overrides[key])
            self.override_status_var.set("這張已有完整單張例外設定")
            self.logo_scope_var.set("目前選擇只套用到這一張")
        else:
            self.single_override_var.set(False)
            self._set_controls(self.global_settings)
            self.override_status_var.set("目前使用整批共用設定")
            self.logo_scope_var.set("目前選擇會套用到整批")

    def toggle_single_override(self) -> None:
        key = self._current_key()
        if not key:
            self.single_override_var.set(False)
            return
        if self.single_override_var.get():
            self.image_overrides[key] = self._settings_from_controls()
            self.override_status_var.set("這張已啟用單張例外設定")
        else:
            self.image_overrides.pop(key, None)
            self._set_controls(self.global_settings)
            self.override_status_var.set("目前使用整批共用設定")
        self.render_preview()

    def save_current_override(self) -> None:
        key = self._current_key()
        if not key:
            messagebox.showwarning("尚未選圖", "請先選擇圖片資料夾與一張圖片。")
            return
        self.single_override_var.set(True)
        self.image_overrides[key] = self._settings_from_controls()
        self.override_status_var.set("這張的單張設定已儲存")
        self._mark_override_in_list()
        self.render_preview()

    def clear_current_override(self) -> None:
        key = self._current_key()
        if not key:
            return
        self.image_overrides.pop(key, None)
        self.single_override_var.set(False)
        self._set_controls(self.global_settings)
        self.override_status_var.set("已還原為整批共用設定")
        self._mark_override_in_list()
        self.render_preview()

    def _mark_override_in_list(self) -> None:
        if not self.image_infos:
            return
        for idx, info in enumerate(self.image_infos, start=1):
            mark = "★" if str(info.path.resolve()) in self.image_overrides else " "
            self.image_listbox.delete(idx - 1)
            self.image_listbox.insert(idx - 1, f"{mark}{idx:02d}  {info.path.name}")
        self._sync_list_selection()

    def settings_for_info(self, info: ImageInfo) -> dict[str, float | str]:
        return self.image_overrides.get(str(info.path.resolve()), self.global_settings)

    def update_current_image_label(self) -> None:
        if not self.image_infos:
            self.current_image_var.set("尚未載入圖片")
            return
        info = self.image_infos[self.preview_index]
        self.current_image_var.set(f"{self.preview_index + 1}/{len(self.image_infos)}　{info.path.name}　{info.width}×{info.height}")

    def update_naming_preview(self) -> None:
        base = self.sanitize_output_name(self.output_name_var.get()) or "批次圖片"
        count = max(1, len(self.image_infos))
        digits = max(2, len(str(count)))
        ext = self._example_extension()
        last = str(count).zfill(digits)
        self.naming_preview_var.set(f"輸出檔名預覽：{base}_{'1'.zfill(digits)}{ext} ～ {base}_{last}{ext}")

    def _example_extension(self) -> str:
        fmt = self.output_format_var.get()
        if fmt == "png":
            return ".png"
        if fmt == "jpg":
            return ".jpg"
        if fmt == "webp":
            return ".webp"
        if self.image_infos:
            return self.image_infos[0].path.suffix.lower()
        return ".png"

    @staticmethod
    def sanitize_output_name(value: str) -> str:
        cleaned = "".join(ch for ch in value.strip() if ch not in '<>:"/\\|?*')
        return cleaned.rstrip(". ")

    def reset_offsets(self) -> None:
        self.offset_x_var.set(0.0)
        self.offset_y_var.set(0.0)
        self.render_preview()

    def _on_preview_press(self, event: tk.Event) -> None:
        bbox = self._preview_logo_bbox
        if not bbox or not self.selected_logo_path:
            self._drag_start = None
            return
        x1, y1, x2, y2 = bbox
        if x1 <= event.x <= x2 and y1 <= event.y <= y2:
            self._drag_start = (event.x, event.y, self.offset_x_var.get(), self.offset_y_var.get())
            self.preview_canvas.configure(cursor="fleur")
        else:
            self._drag_start = None

    def _on_preview_drag(self, event: tk.Event) -> None:
        if not self._drag_start or not self.image_infos or self._preview_scale <= 0:
            return
        sx, sy, ox, oy = self._drag_start
        info = self.image_infos[self.preview_index]
        dx_original = (event.x - sx) / self._preview_scale
        dy_original = (event.y - sy) / self._preview_scale
        self.offset_x_var.set(max(-50.0, min(50.0, ox + dx_original / info.width * 100.0)))
        self.offset_y_var.set(max(-50.0, min(50.0, oy + dy_original / info.height * 100.0)))
        self.render_preview()

    def _on_preview_release(self, _event: tk.Event) -> None:
        self._drag_start = None
        self.preview_canvas.configure(cursor="")

    def render_preview(self) -> None:
        if not self._loading_image_settings:
            if self.single_override_var.get() and self._current_key():
                self.image_overrides[self._current_key()] = self._settings_from_controls()
            else:
                self.global_settings = self._settings_from_controls()
        self.preview_canvas.delete("all")
        self._preview_logo_bbox = None
        width = max(100, self.preview_canvas.winfo_width())
        height = max(100, self.preview_canvas.winfo_height())
        if not self.image_infos:
            self.preview_canvas.create_text(width // 2, height // 2, text="請先選擇圖片資料夾", font=("Microsoft JhengHei", 18), fill="#555")
            return
        info = self.image_infos[self.preview_index]
        try:
            with Image.open(checked_path(info.path, "file")) as img:
                img = ImageOps.exif_transpose(img).convert("RGBA")
                settings = self.settings_for_info(info)
                no_logo = not str(settings.get("logo_path", ""))
                composite = img.copy() if no_logo else self.apply_logo_to_image(img.copy(), settings)
                max_w, max_h = width - 30, height - 30
                scale = min(max_w / composite.width, max_h / composite.height, 1.0)
                disp_size = (max(1, round(composite.width * scale)), max(1, round(composite.height * scale)))
                composite = composite.resize(disp_size, Image.Resampling.LANCZOS)
                bg = Image.new("RGB", composite.size, "white")
                bg.paste(composite, mask=composite.getchannel("A"))
                self.preview_photo = ImageTk.PhotoImage(bg)
                origin_x = (width - disp_size[0]) // 2
                origin_y = (height - disp_size[1]) // 2
                self._preview_image_origin = (origin_x, origin_y)
                self._preview_scale = scale
                self.preview_canvas.create_image(origin_x, origin_y, image=self.preview_photo, anchor="nw")
                if no_logo:
                    self.preview_canvas.create_text(width // 2, 12, text="尚未套用 Logo / No Logo applied", fill="red")
                logo_for_preview = str(settings.get("logo_path", ""))
                if logo_for_preview:
                    with Image.open(checked_path(logo_for_preview, "file")) as lf:
                        logo = lf.convert("RGBA")
                    target_w = max(1, round(img.width * float(settings["logo_size"]) / 100.0))
                    target_h = max(1, round(logo.height * (target_w / logo.width)))
                    margin = round(min(img.width, img.height) * float(settings["margin"]) / 100.0)
                    lx, ly = self.calculate_position(img.size, (target_w, target_h), margin, str(settings["position"]), settings)
                    x1 = origin_x + round(lx * scale)
                    y1 = origin_y + round(ly * scale)
                    x2 = x1 + round(target_w * scale)
                    y2 = y1 + round(target_h * scale)
                    self._preview_logo_bbox = (x1, y1, x2, y2)
                    self.preview_canvas.create_rectangle(x1, y1, x2, y2, outline="#1683ff", width=2, dash=(5, 3))
                    self.preview_canvas.create_text(x1 + 5, y1 + 5, text="拖曳", anchor="nw", fill="#1683ff", font=("Microsoft JhengHei", 9, "bold"))
        except Exception as exc:
            self.preview_canvas.create_text(width // 2, height // 2, text=f"預覽失敗\n{exc}", font=("Microsoft JhengHei", 14), fill="red")

    def apply_logo_to_image(self, image: Image.Image, settings: Optional[dict[str, float | str]] = None) -> Image.Image:
        settings = self._settings_from_controls() if settings is None else settings
        logo_path_value = str(settings.get("logo_path", ""))
        if not logo_path_value:
            raise ValueError("缺少有效 Logo / Missing valid Logo")
        logo_path = checked_path(logo_path_value, "file")
        try:
            with Image.open(logo_path) as logo_file:
                logo = logo_file.convert("RGBA")
                logo.load()
        except Exception as exc:
            raise ValueError(f"Logo 無法讀取 / Invalid Logo: {logo_path.name}: {exc}") from exc
        target_width = max(1, round(image.width * float(settings["logo_size"]) / 100.0))
        ratio = target_width / logo.width
        target_height = max(1, round(logo.height * ratio))
        logo = logo.resize((target_width, target_height), Image.Resampling.LANCZOS)

        opacity = int(max(0, min(100, float(settings["opacity"]))) * 255 / 100)
        if opacity < 255:
            alpha = logo.getchannel("A").point(lambda p: p * opacity // 255)
            logo.putalpha(alpha)

        margin = round(min(image.width, image.height) * float(settings["margin"]) / 100.0)
        x, y = self.calculate_position(image.size, logo.size, margin, str(settings["position"]), settings)
        overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
        overlay.alpha_composite(logo, (x, y))
        return Image.alpha_composite(image.convert("RGBA"), overlay)

    def calculate_position(self, image_size: tuple[int, int], logo_size: tuple[int, int], margin: int, position: Optional[str] = None, settings: Optional[dict[str, float | str]] = None) -> tuple[int, int]:
        iw, ih = image_size
        lw, lh = logo_size
        x_left = margin
        x_center = (iw - lw) // 2
        x_right = iw - lw - margin
        y_top = margin
        y_center = (ih - lh) // 2
        y_bottom = ih - lh - margin
        positions = {
            "top_left": (x_left, y_top),
            "top_center": (x_center, y_top),
            "top_right": (x_right, y_top),
            "center_left": (x_left, y_center),
            "center": (x_center, y_center),
            "center_right": (x_right, y_center),
            "bottom_left": (x_left, y_bottom),
            "bottom_center": (x_center, y_bottom),
            "bottom_right": (x_right, y_bottom),
        }
        x, y = positions.get(position or self.position_var.get(), positions["bottom_center"])
        settings = settings or self._settings_from_controls()
        x += round(iw * float(settings.get("offset_x", 0.0)) / 100.0)
        y += round(ih * float(settings.get("offset_y", 0.0)) / 100.0)
        return max(0, min(iw - lw, x)), max(0, min(ih - lh, y))

    def _assert_export_dirs(self, source: Path, parent: Path, output: Path,
                            source_id: tuple[int, int], parent_id: tuple[int, int],
                            *, output_id: Optional[tuple[int, int]] = None) -> None:
        if directory_identity(source) != source_id or directory_identity(parent) != parent_id:
            raise UnsafePath("確認後資料夾已變更 / Source or output parent changed.")
        candidate = checked_path(output, "dir", allow_missing=output_id is None)
        unrelated_paths(checked_path(source, "dir"), candidate)
        if candidate != output:
            raise UnsafePath("輸出路徑已改變 / Output path changed.")
        if output_id is not None and directory_identity(output) != output_id:
            raise UnsafePath("輸出資料夾已變更 / Output directory changed.")

    def _safe_image(self, info: ImageInfo, source: Path) -> Path:
        p = checked_path(info.path, "file")
        if p.parent != source:
            raise UnsafePath("來源圖片不在已選資料夾 / Image is outside selected source.")
        return p

    def _unique_output_dir(self, source: Path, parent: Path, name: str) -> Path:
        # Validate even the originally requested candidate: a collision must be
        # refused, not concealed by switching to a sibling name.
        for n in range(1, 10001):
            raw = parent / (name if n == 1 else f"{name}_{n}")
            candidate = checked_path(raw, "dir", allow_missing=True)
            unrelated_paths(source, candidate)
            try:
                raw.lstat()
            except FileNotFoundError:
                return candidate
        raise UnsafePath("找不到唯一輸出資料夾 / No unique output folder available.")

    def batch_process(self) -> None:
        if not self.image_infos:
            messagebox.showwarning("缺少圖片", "請先選擇待處理圖片資料夾。")
            return
        if not self.output_parent or not self.source_folder:
            messagebox.showwarning("缺少輸出位置", "請先選擇來源與輸出母資料夾。")
            return
        base_name = self.sanitize_output_name(self.output_name_var.get())
        if not base_name:
            messagebox.showwarning("名稱不完整", "請輸入批次名稱。")
            return
        count = len(self.image_infos)
        try:
            source = checked_path(self.source_folder, "dir")
            parent = checked_path(self.output_parent, "dir")
            source_id, parent_id = directory_identity(source), directory_identity(parent)
            output_dir = self._unique_output_dir(source, parent, base_name)
            self._assert_export_dirs(source, parent, output_dir, source_id, parent_id)
            if not self.single_override_var.get():
                self.global_settings = self._settings_from_controls()
            # Snapshot UI choices before any event loop or confirmation.
            plans = [(info, dict(self.settings_for_info(info)), self.output_suffix(info.path))
                     for info in self.image_infos]
        except Exception as exc:
            self.status_var.set(f"輸出停止 / Export blocked: {exc}")
            messagebox.showerror("不安全的輸出 / Unsafe export", str(exc))
            return
        digits = max(2, len(str(count)))
        summary = (
            f"圖片數量 / Images: {count}\n輸出格式 / Format: {self.output_format_var.get()}\n"
            f"新輸出資料夾 / New output folder:\n{output_dir}\n\n"
            "不清理或覆蓋既有資料夾。各張 Logo 無效時列為失敗。\n"
            "No existing directory is cleared or overwritten. Invalid Logos fail.\n"
            "確定開始批次處理嗎？ / Start batch export?"
        )
        if not messagebox.askyesno("批次處理確認 / Confirm batch", summary):
            self.status_var.set(f"成功 0，跳過 {count}，失敗 0（取消） / Cancelled")
            return
        try:
            # Never write before the above confirmation; no exist_ok reuse.
            self._assert_export_dirs(source, parent, output_dir, source_id, parent_id)
            output_dir.mkdir(exist_ok=False)
            output_id = directory_identity(output_dir)
            self._assert_export_dirs(source, parent, output_dir, source_id, parent_id, output_id=output_id)
        except Exception as exc:
            self.status_var.set(f"輸出停止 / Export blocked: {exc}")
            messagebox.showerror("輸出停止 / Export blocked", str(exc))
            return

        self.last_output_dir = output_dir
        self._batch_outputs = {}
        self._batch_context = (source, parent, output_dir, source_id, parent_id, output_id, base_name)
        progress = tk.Toplevel(self)
        progress.title("批次處理中")
        progress.geometry("520x170")
        progress.transient(self)
        progress.grab_set()
        progress_label = ttk.Label(progress, text="準備開始……", padding=15)
        progress_label.pack(fill="x")
        bar = ttk.Progressbar(progress, maximum=count, length=460)
        bar.pack(pady=8)
        count_label = ttk.Label(progress, text=f"0 / {count}")
        count_label.pack()
        success = 0
        failures: list[str] = []
        skipped = 0
        try:
            for idx, (info, settings, suffix) in enumerate(plans, start=1):
                progress_label.config(text=f"正在處理：{info.path.name}")
                try:
                    self._assert_export_dirs(source, parent, output_dir, source_id, parent_id, output_id=output_id)
                except Exception as exc:
                    skipped = count - idx + 1
                    failures.append(f"安全停止 / Safety stop: {exc}")
                    break
                try:
                    p = self._safe_image(info, source)
                    original = file_identity(p)
                    with Image.open(p) as src:
                        src = ImageOps.exif_transpose(src).convert("RGBA")
                        result = self.apply_logo_to_image(src, settings)
                    output_path = output_dir / f"{base_name}_{str(idx).zfill(digits)}{suffix}"
                    self._assert_export_dirs(source, parent, output_dir, source_id, parent_id, output_id=output_id)
                    if file_identity(p) != original:
                        raise UnsafePath("來源處理中變更 / Source changed during processing.")
                    self.save_result(result, output_path)
                    self._batch_outputs[str(p)] = (output_path, file_identity(output_path))
                    success += 1
                except Exception as exc:
                    failures.append(f"{info.path.name}：{exc}")
                bar["value"] = idx
                count_label.config(text=f"{idx} / {count}")
                # Idle tasks only: no user input/re-entrant export while writing.
                progress.update_idletasks()
        finally:
            progress.destroy()
        failed = count - success - skipped
        self.status_var.set(f"成功 {success}，跳過 {skipped}，失敗 {failed} / Success {success}, skipped {skipped}, failed {failed}")
        message = (
            f"批次處理結束 / Batch ended\n成功 / Success: {success}\n"
            f"跳過 / Skipped: {skipped}\n失敗 / Failed: {failed}\n輸出位置 / Output:\n{output_dir}"
        )
        if failures:
            message += "\n\n錯誤 / Errors:\n" + "\n".join(failures[:5])
        messagebox.showinfo("批次結果 / Batch result", message)

    def process_current_image(self) -> None:
        if not self.image_infos or not self._batch_context:
            messagebox.showwarning("尚未批次輸出", "請先完成本次批次輸出；不使用猜測的舊資料夾。")
            return
        source, parent, output_dir, source_id, parent_id, output_id, base_name = self._batch_context
        info = self.image_infos[self.preview_index]
        settings = self._settings_from_controls()
        try:
            self._assert_export_dirs(source, parent, output_dir, source_id, parent_id, output_id=output_id)
            if checked_path(self.source_folder, "dir") != source or checked_path(self.output_parent, "dir") != parent:
                raise UnsafePath("已切換資料夾 / Folder selection changed; export a new batch.")
            p = self._safe_image(info, source)
            original = file_identity(p)
            if self.sanitize_output_name(self.output_name_var.get()) != base_name:
                raise UnsafePath("已切換批次名稱 / Batch name changed; export a new batch.")
            record = self._batch_outputs.get(str(p))
            if not record:
                raise UnsafePath("本次批次未成功建立此圖 / No successful output for this image in the current batch.")
            output_path, expected = record
            if output_path.parent != output_dir or self.output_suffix(info.path) != output_path.suffix:
                raise UnsafePath("輸出格式已變更 / Output format changed; export a new batch.")
            if file_identity(output_path) != expected:
                raise UnsafePath("完成圖已變更 / Previous result changed; export a new batch.")
            with Image.open(p) as src:
                src = ImageOps.exif_transpose(src).convert("RGBA")
                result = self.apply_logo_to_image(src, settings)
            if not messagebox.askyesno("單張重做確認 / Confirm re-export", f"只更新本次成功產生的完成圖 / Replace only this verified output:\n{output_path}"):
                self.status_var.set("成功 0，跳過 1，失敗 0（取消） / Cancelled")
                return
            self._assert_export_dirs(source, parent, output_dir, source_id, parent_id, output_id=output_id)
            if file_identity(p) != original or file_identity(output_path) != expected:
                raise UnsafePath("確認後檔案已變更 / Source or previous result changed.")
            staging = output_dir / f"__redo_{uuid.uuid4().hex}{output_path.suffix}"
            self.save_result(result, staging)
            self._assert_export_dirs(source, parent, output_dir, source_id, parent_id, output_id=output_id)
            if file_identity(p) != original or file_identity(output_path) != expected:
                raise UnsafePath(f"檔案已變更，未更新；暫存檔保留 / Changed, not replaced; staging retained: {staging}")
            # Atomic replacement is limited to the known, unchanged, generated
            # output of the current in-memory batch; no fallback or guessing.
            os.replace(staging, output_path)
            self._batch_outputs[str(p)] = (output_path, file_identity(output_path))
            self.image_overrides[str(p)] = settings
            self.single_override_var.set(True)
            self._mark_override_in_list()
        except Exception as exc:
            self.status_var.set("成功 0，跳過 0，失敗 1 / Failed 1")
            messagebox.showerror("單張重做失敗 / Re-export failed", str(exc))
            return
        self.status_var.set(f"成功 1，跳過 0，失敗 0：{output_path.name} / Success 1")
        messagebox.showinfo("單張完成 / Re-export complete", f"只更新本次成功產生的完成圖 / Updated only this verified output:\n{output_path}")


    def copy_current_settings(self) -> None:
        if not self.image_infos:
            messagebox.showwarning("尚未選圖", "請先選擇圖片。")
            return
        info = self.image_infos[self.preview_index]
        self.settings_clipboard = dict(self.settings_for_info(info))
        logo_name = Path(str(self.settings_clipboard.get("logo_path", ""))).stem or "未指定"
        self.status_var.set(f"已複製目前設定（Logo：{logo_name}）")

    def paste_settings_to_selected(self) -> None:
        if not self.settings_clipboard:
            messagebox.showinfo("尚未複製", "請先按「複製目前設定」。")
            return
        selections = list(self.image_listbox.curselection())
        if not selections and self.image_infos:
            selections = [self.preview_index]
        if not selections:
            return
        for idx in selections:
            key = str(self.image_infos[idx].path.resolve())
            self.image_overrides[key] = dict(self.settings_clipboard)
        self._mark_override_in_list()
        self._load_current_image_settings()
        self.render_preview()
        self.status_var.set(f"已將設定貼到 {len(selections)} 張圖片")

    def save_project(self) -> None:
        file_path = filedialog.asksaveasfilename(
            title="儲存 Logo 批次專案", defaultextension=".lbp",
            filetypes=[("Logo 批次專案", "*.lbp")]
        )
        if not file_path:
            return
        data = {
            "version": APP_VERSION,
            "source_folder": str(self.source_folder or ""),
            "output_parent": str(self.output_parent or ""),
            "output_name": self.output_name_var.get(),
            "output_format": self.output_format_var.get(),
            "global_settings": self.global_settings,
            "image_overrides": self.image_overrides,
        }
        try:
            Path(file_path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            self.status_var.set(f"專案已儲存：{Path(file_path).name}")
        except Exception as exc:
            messagebox.showerror("專案儲存失敗", str(exc))

    def open_project(self) -> None:
        file_path = filedialog.askopenfilename(
            title="開啟 Logo 批次專案", filetypes=[("Logo 批次專案", "*.lbp")]
        )
        if not file_path:
            return
        try:
            data = json.loads(Path(file_path).read_text(encoding="utf-8"))
            source = Path(str(data.get("source_folder", "")))
            self.source_folder = checked_path(source, "dir")
            self.output_parent = Path(str(data.get("output_parent", ""))) if data.get("output_parent") else None
            if self.output_parent:
                self.output_path_label.config(text=str(self.output_parent))
            self.output_name_var.set(str(data.get("output_name", "批次圖片")))
            fmt = str(data.get("output_format", "keep"))
            self.output_format_var.set(fmt if fmt in OUTPUT_FORMATS else "keep")
            self.format_combo.set(OUTPUT_FORMATS[self.output_format_var.get()])
            self.global_settings = dict(data.get("global_settings", self.global_settings))
            self.scan_source_folder()
            valid_paths = {str(info.path.resolve()) for info in self.image_infos}
            self.image_overrides = {
                key: value for key, value in dict(data.get("image_overrides", {})).items()
                if key in valid_paths
            }
            self._mark_override_in_list()
            self._load_current_image_settings()
            self.render_preview()
            self.status_var.set(f"專案已開啟：{Path(file_path).name}")
        except Exception as exc:
            messagebox.showerror("專案開啟失敗", str(exc))

    def output_suffix(self, source_path: Path) -> str:
        fmt = self.output_format_var.get()
        if fmt == "png":
            return ".png"
        if fmt == "jpg":
            return ".jpg"
        if fmt == "webp":
            return ".webp"
        suffix = source_path.suffix.lower()
        if suffix == ".jpeg":
            return ".jpg"
        return suffix

    def save_result(self, result: Image.Image, output_path: Path) -> None:
        suffix = output_path.suffix.lower()
        buffer = io.BytesIO()
        if suffix in {".jpg", ".jpeg"}:
            white = Image.new("RGB", result.size, "white")
            white.paste(result, mask=result.getchannel("A"))
            white.save(buffer, format="JPEG", quality=95, subsampling=0, optimize=True)
        elif suffix == ".png":
            result.save(buffer, format="PNG", optimize=True)
        elif suffix == ".webp":
            result.save(buffer, format="WEBP", quality=95, method=6)
        elif suffix == ".bmp":
            result.convert("RGB").save(buffer, format="BMP")
        elif suffix in {".tif", ".tiff"}:
            result.save(buffer, format="TIFF")
        else:
            raise ValueError(f"Unsupported output format: {suffix}")
        target = checked_path(output_path, "file", allow_missing=True)
        # Exclusive create; even a late pre-existing ordinary file is never
        # truncated. An interrupted write may leave a partial new file, but
        # the batch will count it as failed and cannot re-export it.
        with target.open("xb") as fp:
            fp.write(buffer.getbuffer())
            fp.flush()
            os.fsync(fp.fileno())


    def open_output_folder(self) -> None:
        target = getattr(self, "last_output_dir", None) or self.output_parent
        if not target or not Path(target).exists():
            messagebox.showinfo("尚無輸出資料夾", "請先完成一次批次輸出，或先選擇輸出位置。")
            return
        path = str(target)
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.run(["open", path], check=False)
            else:
                subprocess.run(["xdg-open", path], check=False)
        except Exception as exc:
            messagebox.showerror("無法開啟資料夾", str(exc))


if __name__ == "__main__":
    app = LogoBatchTool()
    app.mainloop()
