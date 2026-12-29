#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import html
import base64
import copy
import re
import socket
import subprocess
import tempfile
import webbrowser
import warnings
import PySide6
import shiboken6
from urllib import error as urllib_error
from urllib import request as urllib_request
from pathlib import Path
from qt_compat import *
from calculator import PenaltyCalculator
from data.suc_tanimlari import suc_tanimlari
from widgets.penalty_sentence_widget import PenaltySentenceWidget
from widgets.drag_drop_list import DragDropListWidget
from forms.base_form import NoWheelComboBox
from udf_exporter import TEMP_UDF_DIR_NAME, export_html_to_temp_udf, cleanup_udf_temp_dir
from template_registry import get_registry
from penalty_duration_registry import get_penalty_duration_registry
from ratio_registry import get_penalty_ratio_registry
from utils.messagebox_utils import ask_yes_no

CURRENT_VERSION = "1.6"
UPDATE_PAGE_URL = "https://cezamatik.blogspot.com/p/cezakurmatiksurum.html"

APP_DIR = Path(__file__).resolve().parent
ICON_DIR = APP_DIR / "assets" / "icons"
ASSETS_DIR = APP_DIR / "assets"
APP_ICON_PATH = ASSETS_DIR / "logo.ico"

# QSS `url(...)` içinde mutlak dosya yolu kullan (Windows'ta en stabil davranış).
SCROLL_ICON_UP = (ICON_DIR / "scroll_up.svg").resolve().as_posix()
SCROLL_ICON_DOWN = (ICON_DIR / "scroll_down.svg").resolve().as_posix()
SCROLL_ICON_LEFT = (ICON_DIR / "scroll_left.svg").resolve().as_posix()
SCROLL_ICON_RIGHT = (ICON_DIR / "scroll_right.svg").resolve().as_posix()


def resolve_runtime_path(path_obj):
    """PyInstaller/normal çalıştırmada dosya yolunu güvenli çöz."""
    try:
        base_dir = Path(getattr(sys, "_MEIPASS"))
        candidate = base_dir / path_obj.name
        if candidate.exists():
            return candidate
    except Exception:
        pass
    return path_obj


def normalize_version_string(version):
    try:
        return ".".join(str(int(part)) for part in str(version).split("."))
    except (TypeError, ValueError):
        return str(version).strip()


def extract_latest_version_from_html(html_content):
    """Sürüm sayfasından gerçek uygulama sürümünü öncelikli alanlardan ayıkla."""
    prioritized_patterns = [
        # Blogger meta description: <meta content=' 1.1' property='og:description'/>
        r"<meta[^>]*content=['\"]\s*(?:&nbsp;|&#160;|\xa0)?\s*(\d+(?:\.\d+){1,2})\s*['\"][^>]*property=['\"]og:description['\"]",
        r"<meta[^>]*property=['\"]og:description['\"][^>]*content=['\"]\s*(?:&nbsp;|&#160;|\xa0)?\s*(\d+(?:\.\d+){1,2})\s*['\"]",
        # JSON-LD description field
        r"\"description\"\s*:\s*\"(?:&nbsp;|&#160;|\u00a0|\s)*(\d+(?:\.\d+){1,2})\"",
        # Page body content
        r"<div class='post-body[^>]*>.*?<p>(?:&nbsp;|&#160;|\xa0|\s)*(\d+(?:\.\d+){1,2})</p>",
    ]
    for pattern in prioritized_patterns:
        match = re.search(pattern, html_content, re.IGNORECASE | re.DOTALL)
        if match:
            return normalize_version_string(match.group(1))

    return None


def is_remote_version_newer(version1, version2):
    try:
        v1_parts = [int(x) for x in normalize_version_string(version1).split(".")]
        v2_parts = [int(x) for x in normalize_version_string(version2).split(".")]
        max_len = max(len(v1_parts), len(v2_parts))
        v1_parts.extend([0] * (max_len - len(v1_parts)))
        v2_parts.extend([0] * (max_len - len(v2_parts)))
        return v1_parts > v2_parts
    except Exception:
        return False


class UpdateCheckThread(QThread):
    updateAvailable = Signal(str)
    noUpdateAvailable = Signal()
    errorOccurred = Signal(str)

    def __init__(self, timeout_seconds=10, parent=None):
        super().__init__(parent)
        self.timeout_seconds = timeout_seconds

    def run(self):
        try:
            req = urllib_request.Request(
                UPDATE_PAGE_URL,
                headers={"User-Agent": "Mozilla/5.0 CezaKurMatik Update Checker"},
            )
            with urllib_request.urlopen(req, timeout=self.timeout_seconds) as response:
                html_content = response.read().decode("utf-8", errors="ignore")

            latest_version = extract_latest_version_from_html(html_content)
            if not latest_version:
                self.errorOccurred.emit("⚠️ Sürüm bilgisi bulunamadı")
                return

            if is_remote_version_newer(latest_version, CURRENT_VERSION):
                self.updateAvailable.emit(latest_version)
            else:
                self.noUpdateAvailable.emit()

        except urllib_error.HTTPError:
            self.errorOccurred.emit("⚠️ Sürüm bilgisi alınamadı")
        except urllib_error.URLError as e:
            reason = str(getattr(e, "reason", "")).lower()
            if "timed out" in reason or "timeout" in reason:
                self.errorOccurred.emit("⏰ Zamanaşımına uğradı\n\nKurum ağı dışında mobil veya ev internetinde deneyiniz!")
            else:
                self.errorOccurred.emit("🌐 İnternet bağlantı hatası\n\nİnternet bağlantınızı kontrol ediniz!")
        except socket.timeout:
            self.errorOccurred.emit("⏰ Zamanaşımına uğradı\n\nKurum ağı dışında mobil veya ev internetinde deneyiniz!")
        except Exception as e:
            error_str = str(e).lower()
            if any(keyword in error_str for keyword in ["timeout", "timed out", "connection"]):
                self.errorOccurred.emit("⏰ Bağlantı zamanaşımına uğradı\n\nKurum ağı dışında mobil veya ev internetinde deneyiniz!")
            else:
                self.errorOccurred.emit("🚫 Güncelleme kontrolü başarısız\n\nDaha sonra tekrar deneyiniz!")

DIALOG_STYLE = """
QDialog {
    background-color: #f8fafc;
}
QLabel {
    color: #334155;
    font-size: 13px;
}
QTextEdit {
    background: #ffffff;
    border: 1px solid #dbe3ee;
    border-radius: 10px;
    padding: 10px;
    color: #1f2937;
    font-size: 13px;
    line-height: 1.45;
}
QComboBox#moduleFilterCombo QAbstractItemView {
    font-size: 12px;
    padding: 1px;
}
QComboBox#moduleFilterCombo QAbstractItemView::item {
    min-height: 18px;
    padding: 1px 8px;
    margin: 0px;
}
QPushButton {
    background-color: #2E86AB;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 13px;
    font-weight: 600;
    min-height: 18px;
}
QPushButton:hover {
    background-color: #24749C;
}
QPushButton:pressed {
    background-color: #1D5F7F;
}
QPushButton#secondary {
    background-color: #64748b;
}
QPushButton#secondary:hover {
    background-color: #475569;
}
QPushButton#templateToolbarBtn {
    background-color: #f3f4f6;
    color: #111827;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
    font-weight: 600;
    min-height: 16px;
}
QPushButton#templateToolbarBtn:hover {
    background-color: #e5e7eb;
}
QPushButton#templateToolbarBtn:pressed {
    background-color: #d1d5db;
}
QPushButton#templateColorBtn {
    background-color: #f3f4f6;
    color: #111827;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 12px;
    font-weight: 600;
    min-height: 18px;
}
QPushButton#templateColorBtn:hover {
    background-color: #e5e7eb;
}

QScrollBar:vertical {
    background: rgba(226, 232, 240, 0.56);
    width: 18px;
    margin: 14px 2px 14px 2px;
    border-radius: 9px;
}

QScrollBar::handle:vertical {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 rgba(255, 255, 255, 0.98),
                                stop:1 rgba(226, 232, 240, 1.0));
    border: 1px solid rgba(148, 163, 184, 0.95);
    border-radius: 9px;
    min-height: 42px;
}

QScrollBar::handle:vertical:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 rgba(255, 255, 255, 1.0),
                                stop:1 rgba(241, 245, 249, 1.0));
}

QScrollBar::handle:vertical:pressed {
    background: rgba(226, 232, 240, 1.0);
}

QScrollBar::sub-line:vertical {
    subcontrol-origin: margin;
    subcontrol-position: top;
    background: transparent;
    border: none;
    height: 14px;
    border-radius: 0px;
}

QScrollBar::up-arrow:vertical {
    image: url("__SCROLL_ICON_UP__");
    width: 8px;
    height: 8px;
    background: transparent;
}

QScrollBar::add-line:vertical {
    subcontrol-origin: margin;
    subcontrol-position: bottom;
    background: transparent;
    border: none;
    height: 14px;
    border-radius: 0px;
}

QScrollBar::down-arrow:vertical {
    image: url("__SCROLL_ICON_DOWN__");
    width: 8px;
    height: 8px;
    background: transparent;
}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: transparent;
    border: none;
}

QScrollBar:horizontal {
    background: rgba(226, 232, 240, 0.56);
    height: 18px;
    margin: 2px 14px 2px 14px;
    border-radius: 9px;
}

QScrollBar::handle:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 rgba(255, 255, 255, 0.98),
                                stop:1 rgba(226, 232, 240, 1.0));
    border: 1px solid rgba(148, 163, 184, 0.95);
    border-radius: 9px;
    min-width: 42px;
}

QScrollBar::handle:horizontal:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 rgba(255, 255, 255, 1.0),
                                stop:1 rgba(241, 245, 249, 1.0));
}

QScrollBar::handle:horizontal:pressed {
    background: rgba(226, 232, 240, 1.0);
}

QScrollBar::sub-line:horizontal {
    subcontrol-origin: margin;
    subcontrol-position: left;
    background: transparent;
    border: none;
    width: 14px;
    border-radius: 0px;
}

QScrollBar::left-arrow:horizontal {
    image: url("__SCROLL_ICON_LEFT__");
    width: 8px;
    height: 8px;
    background: transparent;
}

QScrollBar::add-line:horizontal {
    subcontrol-origin: margin;
    subcontrol-position: right;
    background: transparent;
    border: none;
    width: 14px;
    border-radius: 0px;
}

QScrollBar::right-arrow:horizontal {
    image: url("__SCROLL_ICON_RIGHT__");
    width: 8px;
    height: 8px;
    background: transparent;
}

QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {
    background: transparent;
    border: none;
}
"""

# Fill icon urls for QSS at import time (avoid `.format` because QSS uses `{}` heavily).
DIALOG_STYLE = (
    DIALOG_STYLE
    .replace("__SCROLL_ICON_UP__", SCROLL_ICON_UP)
    .replace("__SCROLL_ICON_DOWN__", SCROLL_ICON_DOWN)
    .replace("__SCROLL_ICON_LEFT__", SCROLL_ICON_LEFT)
    .replace("__SCROLL_ICON_RIGHT__", SCROLL_ICON_RIGHT)
)

EDITABLE_TABLE_DIALOG_STYLE = DIALOG_STYLE + """
QTableWidget QLineEdit {
    padding: 2px 6px;
    margin: 1px;
    border: 1px solid #60a5fa;
    border-radius: 4px;
    min-height: 0px;
}
"""

MANAGER_DIALOG_STYLE = DIALOG_STYLE + """
QTableWidget {
    background: #ffffff;
    alternate-background-color: #f8fafc;
    border: 1px solid #cfd8e3;
    border-radius: 12px;
    gridline-color: #e8eef5;
    color: #1f2937;
    font-size: 12px;
    selection-background-color: #dbeafe;
    selection-color: #1e3a8a;
}

QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid #edf2f7;
}

QHeaderView::section {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #f8fbff, stop:1 #e8f0fb);
    color: #243b53;
    border: none;
    border-bottom: 1px solid #d6e2f0;
    border-right: 1px solid #e2e8f0;
    padding: 9px 10px;
    font-size: 12px;
    font-weight: 700;
}

QTableCornerButton::section {
    background: #eef4fb;
    border: none;
    border-right: 1px solid #e2e8f0;
    border-bottom: 1px solid #d7e2f0;
}

QLineEdit {
    background: #ffffff;
    border: 1px solid #cfd8e3;
    border-radius: 8px;
    padding: 8px 10px;
    color: #1f2937;
    font-size: 12px;
}

QLineEdit:focus {
    border: 1px solid #60a5fa;
    background: #ffffff;
}

QCheckBox {
    color: #334155;
    font-size: 12px;
}

QPushButton {
    background-color: #3b82f6;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 12px;
    font-weight: 600;
    min-height: 18px;
}

QPushButton:hover {
    background-color: #2563eb;
}

QPushButton:pressed {
    background-color: #1d4ed8;
}

QPushButton#secondary {
    background-color: #64748b;
}

QPushButton#secondary:hover {
    background-color: #475569;
}
"""


def apply_dialog_window_flags(dialog):
    flags = dialog.windowFlags()
    flags &= ~Qt.WindowContextHelpButtonHint
    flags |= Qt.WindowTitleHint | Qt.WindowSystemMenuHint | Qt.WindowCloseButtonHint
    dialog.setWindowFlags(flags)


def get_desktop_path():
    if os.name != "nt":
        return Path.home() / "Desktop"

    try:
        import ctypes
        from ctypes import wintypes

        class GUID(ctypes.Structure):
            _fields_ = [
                ("Data1", wintypes.DWORD),
                ("Data2", wintypes.WORD),
                ("Data3", wintypes.WORD),
                ("Data4", wintypes.BYTE * 8),
            ]

        folder_id_desktop = GUID(
            0xB4BFCC3A,
            0xDB2C,
            0x424C,
            (wintypes.BYTE * 8)(0xB0, 0x29, 0x7F, 0xE9, 0x9A, 0x87, 0xC6, 0x41),
        )
        path_ptr = ctypes.c_wchar_p()
        result = ctypes.windll.shell32.SHGetKnownFolderPath(
            ctypes.byref(folder_id_desktop), 0, None, ctypes.byref(path_ptr)
        )
        if result == 0 and path_ptr.value:
            desktop = Path(path_ptr.value)
            ctypes.windll.ole32.CoTaskMemFree(path_ptr)
            return desktop
    except Exception:
        pass

    candidates = [
        Path.home() / "Desktop",
        Path.home() / "OneDrive" / "Masaüstü",
        Path.home() / "OneDrive" / "Desktop",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return Path.home()


def create_desktop_shortcut_if_needed():
    if os.name != "nt" or not getattr(sys, "frozen", False):
        return

    try:
        target_path = Path(sys.executable).resolve()
        desktop_path = get_desktop_path()
        shortcut_path = desktop_path / "CezaKurMatik.lnk"
        legacy_shortcut_path = desktop_path / "Ceza KurMat'ik.lnk"

        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

        def write_lnk(path):
            def ps_string(value):
                return "'" + str(value).replace("'", "''") + "'"

            ps_script = (
                "$shortcutPath = " + ps_string(path) + "; "
                "$targetPath = " + ps_string(target_path) + "; "
                "$workingDirectory = " + ps_string(target_path.parent) + "; "
                "$iconLocation = " + ps_string(f"{target_path},0") + "; "
                "$shell = New-Object -ComObject WScript.Shell; "
                "$shortcut = $shell.CreateShortcut($shortcutPath); "
                "$shortcut.TargetPath = $targetPath; "
                "$shortcut.WorkingDirectory = $workingDirectory; "
                "$shortcut.IconLocation = $iconLocation; "
                "$shortcut.Save()"
            )
            encoded_script = base64.b64encode(ps_script.encode("utf-16le")).decode("ascii")
            return subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-EncodedCommand",
                    encoded_script,
                ],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                startupinfo=startupinfo,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )

        result = write_lnk(shortcut_path)
        if legacy_shortcut_path.exists():
            write_lnk(legacy_shortcut_path)

        if not shortcut_path.exists() or result.returncode != 0:
            url_shortcut = shortcut_path.with_suffix(".url")
            if not url_shortcut.exists():
                url_shortcut.write_text(
                    "[InternetShortcut]\n"
                    f"URL=file:///{target_path.as_posix()}\n"
                    f"IconFile={target_path}\n"
                    "IconIndex=0\n",
                    encoding="utf-8",
                )
    except Exception:
        pass


class PlaceholderTemplateDialog(QDialog):
    """Hüküm Metinlerini Değiştir bölümü için geçici pencere."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Hüküm Metinlerini Değiştir")
        self.setMinimumSize(520, 240)
        apply_dialog_window_flags(self)
        self.setStyleSheet(MANAGER_DIALOG_STYLE)

        layout = QVBoxLayout(self)
        title = QLabel("Hüküm Metinlerini Değiştir")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #1f2937;")
        layout.addWidget(title)
        text = QLabel(
            "Bu bölüm hazırlandı.\n"
            "Detaylı düzenleme alanı bir sonraki adımda eklenecek."
        )
        text.setWordWrap(True)
        text.setStyleSheet("font-size: 13px; color: #374151;")
        layout.addWidget(text)
        layout.addStretch()
        btn = QPushButton("Kapat")
        btn.setObjectName("secondary")
        btn.clicked.connect(self.accept)
        layout.addWidget(btn, alignment=Qt.AlignRight)


class AboutAppDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Uygulama Hakkında")
        self.setMinimumSize(640, 420)
        apply_dialog_window_flags(self)
        self.setStyleSheet(MANAGER_DIALOG_STYLE)

        layout = QVBoxLayout(self)
        title = QLabel("Ceza Hükmü Kurma Uygulaması")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1f2937;")
        layout.addWidget(title)
        body = QTextEdit()
        body.setReadOnly(True)
        body.setHtml(
            f"""
            <h3 style="color:#2563eb;">Sürüm: {CURRENT_VERSION}</h3>
            <h3>Künye / Teknik Bilgi</h3>
            <ul>
              <li><b>Uygulama Adı:</b> Ceza KurMat'ik</li>
              <li><b>Uygulama Sürümü:</b> {CURRENT_VERSION}</li>
              <li><b>Programlama Dili:</b> Python ({sys.version.split()[0]})</li>
              <li><b>Arayüz Teknolojisi:</b> {USING_QT_API} (Qt Widgets)</li>
              <li><b>Arayüz Tipi:</b> Masaüstü (QMainWindow tabanlı)</li>
              <li><b>Geliştirici:</b> İshak KOCATEPE</li>
              <li><b>İletişim:</b> adliyeishak@gmail.com</li>
              <li><b>Web:</b> cezamatik.blogspot.com</li>
            </ul>

            <h3>Uygulama Hakkında</h3>
            <p>
              Ceza KurMat'ik, ceza yargılamasında kullanılan hüküm metinlerinin sistematik ve hızlı şekilde
              oluşturulması için geliştirilmiş bir karar metni üretim aracıdır.
              Uygulama; suç tipine göre ceza hesabı, hüküm adımlarının sıralı yönetimi, metin şablonlarının
              özelleştirilmesi ve UDF çıktısı üretimini tek bir çalışma ekranında birleştirir.
            </p>

            <h3>Temel Amaç</h3>
            <ul>
              <li>Hüküm kurma sürecini standartlaştırmak ve hızlandırmak</li>
              <li>Metin tutarlılığını artırmak, manuel yazım hatalarını azaltmak</li>
              <li>Farklı suç tiplerinde ortak/nitelikli hükümleri kontrollü biçimde uygulamak</li>
              <li>Çıktıyı doğrudan kullanılabilir metin/UDF formatında sunmak</li>
            </ul>

            <h3>Başlıca Özellikler</h3>
            <ul>
              <li><b>Suç bazlı form altyapısı:</b> Her suç için fıkra, alt seçenek ve özel kural akışları.</li>
              <li><b>Canlı hesap + canlı metin:</b> Form değiştikçe ceza hesabı ve hüküm metni önizlemesi eşzamanlı güncellenir.</li>
              <li><b>Sıralanabilir hüküm adımları:</b> Hüküm parçaları sürükle-bırak veya ok tuşları ile yeniden düzenlenebilir.</li>
              <li><b>Gelişmiş metin yönetimi:</b> Hüküm Metinlerini Değiştir ekranında şablon bazlı düzenleme ve doğrulama.</li>
              <li><b>Süre/oran yönetimi:</b> Ceza Sürelerini Değiştir ve Oranları Değiştir modülleri ile kalıcı varsayılanlar.</li>
              <li><b>Dışa/içe aktarım:</b> Şablon, süre ve oran özelleştirmeleri JSON/CSV ile taşınabilir.</li>
              <li><b>Final çıktı araçları:</b> UDF kopyala, Word kopyala ve kaydet akışları tek pencerede.</li>
            </ul>

            <h3>Modüler Yapı</h3>
            <ul>
              <li><b>Form katmanı:</b> Suça özgü veri toplama ve kullanıcı etkileşimi.</li>
              <li><b>Hesap katmanı:</b> Ceza adımlarının oran/süre kurallarına göre uygulanması.</li>
              <li><b>Şablon katmanı:</b> Değişkenli metinlerin üretimi ve özelleştirme yönetimi.</li>
              <li><b>Çıktı katmanı:</b> Önizleme, final metin ve UDF dönüştürme işlemleri.</li>
            </ul>

            <h3>Kullanım Alanı</h3>
            <p>
              Uygulama, hüküm metni hazırlama sürecinde karar dilinin standardizasyonuna yardımcı olur.
              Nihai hukuki değerlendirme ve karar sorumluluğu kullanıcıya aittir.
              Metin üretimi, karar vericiye hız ve düzen sağlamak amacıyla destekleyici bir araç olarak tasarlanmıştır.
            </p>

            <h3>Teknik Not</h3>
            <ul>
              <li>Türkçe karakter uyumu ve metin bütünlüğü odaklıdır (UTF-8).</li>
              <li>Arayüz; uzun metin ve yoğun hüküm adımlarında sürdürülebilir kullanım için optimize edilmiştir.</li>
              <li>Sürüm güncellemeleri uygulama içindeki Güncelleme Geçmişi ekranından takip edilebilir.</li>
            </ul>
            """
        )
        layout.addWidget(body)
        btn = QPushButton("Kapat")
        btn.setObjectName("secondary")
        btn.clicked.connect(self.accept)
        layout.addWidget(btn, alignment=Qt.AlignRight)


class ManualDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Kullanım Kılavuzu")
        self.setMinimumSize(760, 560)
        apply_dialog_window_flags(self)
        self.setStyleSheet(MANAGER_DIALOG_STYLE)

        layout = QVBoxLayout(self)
        title = QLabel("Kullanım Kılavuzu")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #1f2937;")
        layout.addWidget(title)

        text = QTextEdit()
        text.setReadOnly(True)
        text.setHtml(
            r"""
            <h3>1. Uygulamanın Amacı</h3>
            <p>
              Ceza KurMat'ik; suç tipine göre ceza hesabı ve hüküm metni üretimini tek ekranda yönetmek için tasarlanmıştır.
              Uygulama; temel suç cümlesi, nitelikli/ortak hükümler, diğer hükümler, yargılama giderleri ve kanun yolları
              bölümlerini birlikte üretir.
            </p>

            <h3>2. Ana Ekran Düzeni</h3>
            <ul>
              <li><b>Sol panel:</b> Suç türü seçimi + form alanları (ceza miktarı, fıkra, nitelikli haller, ortak/diğer hükümler).</li>
              <li><b>Sağ panel:</b> Hüküm parçalarının sıralanabilir listesi + canlı önizleme + Hüküm Oluştur düğmesi.</li>
            </ul>

            <h3>3. Hızlı Kullanım Adımları</h3>
            <ol>
              <li><b>Suç türünü</b> seçin.</li>
              <li><b>Ceza Miktarı</b> alanında yıl/ay/gün ve varsa adli para gün sayısını girin.</li>
              <li><b>Suç Fıkrası</b> seçimini yapın; fıkraya bağlı alt seçenekler otomatik görünür.</li>
              <li>Varsa <b>Nitelikli Haller</b>, <b>Ortak Hükümler</b>, <b>Diğer Hükümler</b>, <b>Yargılama Giderleri</b>, <b>Kanun Yolları</b> alanlarını işaretleyin.</li>
              <li>Sağdaki listede sıralamayı düzenleyin (sürükle-bırak veya ok düğmeleri).</li>
              <li><b>Hüküm Oluştur</b> ile final penceresini açın; metni kopyalayın, kaydedin veya UDF çıktısı alın.</li>
            </ol>

            <h3>4. Sol Panel Alanları (Detay)</h3>
            <h4>4.1 Ceza Miktarı</h4>
            <ul>
              <li>Yıl / Ay / Gün alanları temel ceza çekirdeğini oluşturur.</li>
              <li>Adli para gün sayısı girildiğinde günlük tutar seçimi (20/100 TL veya serbest tutar) aktif olur.</li>
              <li><b>Teşdit Var</b> işaretlenirse metin içinde teşdide ilişkin ifade otomatik eklenir.</li>
            </ul>

            <h4>4.2 Suç Fıkrası</h4>
            <ul>
              <li>Her suç için tanımlı fıkralar listelenir.</li>
              <li>Fıkraya bağlı özel kontroller (ör. alt bent, özel koşul, açıklama/uyarı) dinamik olarak açılır.</li>
              <li>Kanun değişikliği/ek bent uyarıları ilgili seçimde gösterilir.</li>
            </ul>

            <h4>4.3 Kast / Taksir</h4>
            <ul>
              <li>Suç tipine göre <b>Olası Kast</b> veya <b>Bilinçli Taksir</b> seçenekleri görünür.</li>
              <li>Oran alanları manuel değiştirilebilir; hesaplama ve metin birlikte güncellenir.</li>
            </ul>

            <h4>4.4 Nitelikli Haller</h4>
            <ul>
              <li>Nitelikli hal seçenekleri suça/fıkraya göre değişir.</li>
              <li>Birlikte değerlendirilmesi gereken hallerde sistem tek adım metin üretecek şekilde çalışır.</li>
              <li>Oran alanları düzenlenebilir; metindeki oran ifadesi de güncel değeri takip eder.</li>
            </ul>

            <h4>4.5 Ortak Hükümler</h4>
            <ul>
              <li>Teşebbüs, zincirleme suç, haksız tahrik, yaş küçüklüğü, etkin pişmanlık, takdiri indirim, basit yargılama vb. alanları içerir.</li>
              <li>Suça göre aktif/pasif alanlar otomatik belirlenir.</li>
            </ul>

            <h4>4.6 Diğer Hükümler</h4>
            <ul>
              <li>Kazanılmış hak, Seçenek yaptırımlar, hak yoksunluğu, müsadere, mahsup, tekerrür, HAGB, ihbar/kolluk bildirimleri bu alanda yönetilir.</li>
              <li>Kazanılmış hak bölümünde İstinaf/Temyiz seçimine göre CMK 283/1 metni üretilir.</li>
              <li>Diğer hükümler hukuki sıraya göre otomatik düzenlenir; numaralı/numarasız bloklar sistemce ayrılır.</li>
            </ul>

            <h4>4.7 Yargılama Giderleri ve Kanun Yolları</h4>
            <ul>
              <li>Vekalet ücreti ve yargılama gideri satırları ayrı seçimlerle oluşturulur.</li>
              <li>Kanun yolları metni mahkeme türü ve yol seçimine göre otomatik kurulur.</li>
            </ul>

            <h3>5. Sağ Panel ve Önizleme</h3>
            <ul>
              <li>Her hüküm adımı listede bir parça olarak gösterilir.</li>
              <li>Sıralama için:
                <ul>
                  <li>Sürükle-bırak</li>
                  <li>Yukarı / Aşağı ok düğmeleri</li>
                  <li>Sağ tık menüsünden taşıma</li>
                </ul>
              </li>
              <li>Liste sırası değiştikçe önizleme anında güncellenir.</li>
              <li>Önizlemede mavi başlıklar parça türünü, numaralandırma nihai hüküm sırasını gösterir.</li>
            </ul>

            <h3>6. Hüküm Oluştur (Final Penceresi)</h3>
            <ul>
              <li><b>Hüküm Oluştur</b> düğmesi final metin penceresini açar.</li>
              <li>Final metin penceresinde:
                <ul>
                    <li><b>UDF Kopyala</b>: Metni UDF biçimine dönüştürüp panoya alır.</li>
                    <li><b>Word Kopyala</b>: Metni Word'e uygun zengin metin olarak panoya alır.</li>
                    <li><b>Kaydet</b>: Metni dosyaya kaydeder.</li>
                </ul>
              </li>
            </ul>

            <h3>7. Üst Menü Modülleri</h3>
            <h4>7.1 Hüküm Metinlerini Değiştir</h4>
            <ul>
              <li>Şablon bazlı metin düzenleme ekranıdır.</li>
              <li>Gri alanlar kilitli, beyaz alanlar düzenlenebilir segmenttir.</li>
              <li>Doğrulama, önizleme, seçili şablonu veya tüm şablonları varsayılana döndürme desteklenir.</li>
              <li>Özelleştirmeler JSON olarak dışa/içe aktarılabilir.</li>
            </ul>

            <h4>7.2 Ceza Sürelerini Değiştir</h4>
            <ul>
              <li>Tüm suç/fıkra alt sınırlarının yıl/ay/gün ve adli para gün değerlerini merkezi yönetir.</li>
              <li>Satır bazında veya toplu varsayılana dönüş yapılabilir.</li>
              <li>CSV çıktı ve JSON dışa/içe aktarma vardır.</li>
            </ul>

            <h4>7.3 Oranları Değiştir</h4>
            <ul>
              <li>Nitelikli hal, ortak hüküm, kast/taksir ve özel oranların tamamını merkezi yönetir.</li>
              <li>Kaydedilen oranlar yeni formlarda varsayılan olarak uygulanır.</li>
              <li>Satır bazında veya toplu varsayılana dönüş; CSV/JSON dışa-içe aktarma mevcuttur.</li>
            </ul>

            <h3>8. Temizle Düğmesi</h3>
            <ul>
              <li>Aktif formdaki seçimleri sıfırlar.</li>
              <li>Manuel geçici değişiklikleri temizler.</li>
              <li>Oran kutuları kayıtlı varsayılan oran değerlerine döner.</li>
            </ul>

            <h3>9. Veri ve Türkçe Karakter Notları</h3>
            <ul>
              <li>Metin/şablon akışı UTF-8 esaslıdır.</li>
              <li>Şablonlarda placeholder yapısını bozmadan düzenleme yapılması önerilir.</li>
              <li>Hesap adımları değiştikçe önizleme otomatik yenilenir.</li>
            </ul>

            <h3>10. Pratik Öneriler</h3>
            <ul>
              <li>Önce suç fıkrası ve ceza miktarını netleştirin; sonra nitelikli/ortak hükümleri işleyin.</li>
              <li>Son aşamada sağ listeden sıralamayı düzenleyin ve final metni üretin.</li>
              <li>Sık kullandığınız metin/süre/oran setleri için dışa aktarma ile yedek alın.</li>
            </ul>
            """
        )
        layout.addWidget(text)
        btn = QPushButton("Kapat")
        btn.setObjectName("secondary")
        btn.clicked.connect(self.accept)
        layout.addWidget(btn, alignment=Qt.AlignRight)


class HelpDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Yardım")
        self.setMinimumSize(680, 460)
        apply_dialog_window_flags(self)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)
        title = QLabel("Sık Sorulan Sorular ve İletişim")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #1f2937;")
        layout.addWidget(title)

        text = QTextEdit()
        text.setReadOnly(True)
        text.setHtml(
            """
            <h3>Sık Sorulan Sorular</h3>
            <p><b>S:</b> Önizleme ile final metin neden farklı görünür?</p>
            <p><b>C:</b> Önizleme hızlı kontrol içindir; final pencerede UDF odaklı biçimleme uygulanır.</p>
            <p><b>S:</b> Numaralandırma hangi kurala göre yapılıyor?</p>
            <p><b>C:</b> Temel suç + ortak hükümler bir ana akışta; diğer hükümler kendi kural setine göre eklenir.</p>
            <p><b>S:</b> UDF açılmıyorsa ne yapmalıyım?</p>
            <p><b>C:</b> UDF oluşturma hatası mesajını kontrol edin, metindeki biçim bozukluklarını düzeltip tekrar deneyin.</p>
            <h3>İletişim</h3>
            <p>Öneri ve hata bildirimleri için:</p>
            <p><b>E-posta:</b> adliyeishak@gmail.com</p>
            <p><b>Web:</b> cezamatik.blogspot.com</p>
            """
        )
        layout.addWidget(text)
        btn = QPushButton("Kapat")
        btn.setObjectName("secondary")
        btn.clicked.connect(self.accept)
        layout.addWidget(btn, alignment=Qt.AlignRight)


class FileLocationsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Yedeklemeler")
        self.setMinimumSize(760, 540)
        apply_dialog_window_flags(self)
        self.setStyleSheet(MANAGER_DIALOG_STYLE)

        template_registry = get_registry()
        duration_registry = get_penalty_duration_registry()
        ratio_registry = get_penalty_ratio_registry()

        def path_html(path):
            actual_path = str(Path(path))
            home_path = str(Path.home())
            if os.path.normcase(actual_path).startswith(os.path.normcase(home_path)):
                generic_home = str(Path(home_path).parent / "Kullanıcı")
                actual_path = generic_home + actual_path[len(home_path):]
            return f"<code>{html.escape(actual_path)}</code>"

        udf_temp_dir = Path(tempfile.gettempdir()) / TEMP_UDF_DIR_NAME
        desktop_dir = get_desktop_path()

        layout = QVBoxLayout(self)
        title = QLabel("Dosya Kayıt Konumları")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #1f2937;")
        layout.addWidget(title)

        text = QTextEdit()
        text.setReadOnly(True)
        text.setHtml(
            f"""
            <h3>Kalıcı Uygulama Kayıtları</h3>
            <p><b>Hüküm metni özelleştirmeleri:</b><br>
              {path_html(template_registry.overrides_path)}
            </p>
            <p><b>Ceza süresi özelleştirmeleri:</b><br>
              {path_html(duration_registry.overrides_path)}
            </p>
            <p><b>Oran özelleştirmeleri:</b><br>
              {path_html(ratio_registry.overrides_path)}
            </p>

            <h3>Yedek ve Dışa Aktarım Dosyaları</h3>
            <p>
              Şablon, ceza süresi ve oran ekranlarındaki <b>Dışa Aktar</b> veya
              <b>CSV Çıktısı Al</b> işlemleri için sabit bir kayıt klasörü yoktur.
              Dosya, açılan kaydetme penceresinde seçtiğiniz konuma yazılır.
            </p>
            <ul>
              <li>Hüküm metni yedeği: <code>template_overrides.json</code></li>
              <li>Ceza süreleri yedeği: <code>ceza_sureleri_overrides.json</code></li>
              <li>Ceza süreleri listesi: <code>ceza_sureleri.csv</code></li>
              <li>Oran yedeği: <code>ratio_overrides.json</code></li>
              <li>Oran listesi: <code>oranlar.csv</code></li>
            </ul>
            <p><b>Not:</b> Uygulama bunlar dışında otomatik bir yedek klasörü oluşturmaz.</p>

            <h3>Hüküm Çıktıları</h3>
            <p>
              <b>Kaydet:</b> Hüküm metni, kaydetme penceresinde seçtiğiniz klasöre
              <code>.txt</code> veya <code>.docx</code> uzantısıyla yazılır.
            </p>
            <p>
              <b>UDF Kopyala:</b> Oluşturulan UDF dosyası geçici olarak şu klasöre yazılır:<br>
              {path_html(udf_temp_dir)}<br>
              Bu klasör uygulama açılırken ve kapanırken temizlenir; kalıcı arşiv olarak kullanılmamalıdır.
            </p>
            <p>
              <b>Word Kopyala:</b> Metin yalnızca panoya kopyalanır, herhangi bir klasöre dosya yazılmaz.
            </p>

            <h3>Masaüstü Kısayolu</h3>
            <p>
              Kurulu uygulama çalıştırıldığında kısayol şu konumda oluşturulur:<br>
              {path_html(desktop_dir / "CezaKurMatik.lnk")}<br>
              Windows kısayolu oluşturulamazsa aynı konumda <code>CezaKurMatik.url</code> kullanılır.
            </p>
            """
        )
        layout.addWidget(text)

        btn = QPushButton("Kapat")
        btn.setObjectName("secondary")
        btn.clicked.connect(self.accept)
        layout.addWidget(btn, alignment=Qt.AlignRight)


class LicenseDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Lisans")
        self.setMinimumSize(760, 520)
        apply_dialog_window_flags(self)
        self.setStyleSheet(MANAGER_DIALOG_STYLE)

        layout = QVBoxLayout(self)
        title = QLabel("Lisans ve Üçüncü Taraf Bileşenler")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #1f2937;")
        layout.addWidget(title)

        text = QTextEdit()
        text.setReadOnly(True)
        source_release_info = ""
        if qVersion() == "6.11.0" and PySide6.__version__ == "6.11.0" and shiboken6.__version__ == "6.11.0":
            source_release_info = (
                "<h3>Bu sürümde kullanılan kütüphanelerin kaynak kodları</h3>"
                "<p>Qt, PySide6 ve Shiboken6 6.11.0 kaynak arşivleri:</p><ul>"
                "<li>https://github.com/cezateknik/cezakurmtk/releases/download/qt-pyside-6.11.0-kaynak/qt-everywhere-src-6.11.0.tar.xz</li>"
                "<li>https://github.com/cezateknik/cezakurmtk/releases/download/qt-pyside-6.11.0-kaynak/pyside-setup-everywhere-src-6.11.0.tar.xz</li>"
                "</ul>"
            )
        text.setHtml(
            """
            <h3>Bu uygulamada kullanılan arayüz kütüphanesi</h3>
            <p>
              Bu uygulama <b>PySide6 / Qt for Python</b> kullanır.
              Arayüz katmanı, Qt'nin açık kaynak lisans modeli kapsamında sunulmaktadır.
            </p>
            <p>Bu çalıştırmada kullanılan sürümler: Qt <b>{qt_version}</b>,
              PySide6 <b>{pyside_version}</b>, Shiboken6 <b>{shiboken_version}</b>.</p>
            {source_release_info}

            <h3>Uygulamanın kendi kodu ile Qt/PySide6 kodu farklıdır</h3>
            <ul>
              <li><b>Bu uygulamanın kendi kaynak kodu:</b> Uygulamanın geliştiricisine aittir.</li>
              <li><b>Qt / PySide6 kaynak kodu:</b> Üçüncü taraf kütüphane kodudur.</li>
            </ul>
            <p>
              Buradaki lisans açıklamaları esas olarak <b>Qt / PySide6</b> kütüphanesine ilişkindir.
            </p>

            <h3>Kullanılan lisans modeli hakkında kısa bilgi</h3>
            <p>
              PySide6 / Qt açık kaynak kullanımında genel olarak <b>LGPLv3</b> çerçevesinde sunulur.
              Bu, uygulamanın kendi kaynak kodunun her durumda açıklanması gerektiği anlamına gelmez;
              ancak kullanılan Qt/PySide6 bileşenlerine ilişkin bazı yükümlülükler doğurur.
            </p>

            <h3>Kullanıcıya sağlanan temel bilgiler</h3>
            <ul>
              <li>İlgili üçüncü taraf bileşen ve lisans bilgileri uygulama içinde belirtilmiştir.</li>
              <li>Qt / PySide6 kaynak koduna resmi kaynaklar üzerinden erişilebilir.</li>
            </ul>

            <h3>Qt / PySide6 lisans ve kaynak kod bilgileri için resmi bağlantılar</h3>
            <ul>
              <li><b>Qt Lisanslama:</b> https://doc.qt.io/qt-6/licensing.html</li>
              <li><b>Qt LGPL yükümlülükleri:</b> https://www.qt.io/development/open-source-lgpl-obligations</li>
              <li><b>Qt for Python / PySide6 belgeleri:</b> https://doc.qt.io/qtforpython-6/</li>
              <li><b>PySide6 kaynak kodu:</b> https://code.qt.io/cgit/pyside/pyside-setup.git/</li>
              <li><b>Qt sürüm arşivi:</b> https://download.qt.io/archive/qt/</li>
              <li><b>PySide6 ve Shiboken kaynak arşivi:</b> https://download.qt.io/official_releases/QtForPython/pyside6/</li>
            </ul>

            <h3>Çevrim içi erişim bağlantıları</h3>
            <ul>
              <li><b>Depo ana adresi:</b> https://github.com/cezateknik/cezakurmtk/tree/main</li>
              <li><b>THIRD_PARTY.md:</b> https://github.com/cezateknik/cezakurmtk/blob/main/THIRD_PARTY.md</li>
              <li><b>LGPL-3.0.txt:</b> https://github.com/cezateknik/cezakurmtk/blob/main/LGPL-3.0.txt</li>
              <li><b>GPLv3 lisans metni:</b> https://www.gnu.org/licenses/gpl-3.0.html</li>
            </ul>

            <h3>Pratik özet</h3>
            <ul>
              <li>Bu uygulamanın arayüz katmanında <b>PySide6</b> kullanılır.</li>
              <li>Qt/PySide6 üçüncü taraf bileşeni olduğu açıkça belirtilmiştir.</li>
              <li>İlgili resmi lisans ve kaynak kod erişim adresleri yukarıda paylaşılmıştır.</li>
            </ul>

            <h3>Not</h3>
            <p>
              Bu ekran bilgilendirme amaçlıdır. Nihai hukuki değerlendirme gerektiğinde
              resmi lisans metinleri ve yetkin hukuk danışmanlığı esas alınmalıdır.
            </p>
            """.replace("{qt_version}", html.escape(qVersion()))
            .replace("{pyside_version}", html.escape(PySide6.__version__))
            .replace("{shiboken_version}", html.escape(shiboken6.__version__))
            .replace("{source_release_info}", source_release_info)
        )
        layout.addWidget(text)

        btn = QPushButton("Kapat")
        btn.setObjectName("secondary")
        btn.clicked.connect(self.accept)
        layout.addWidget(btn, alignment=Qt.AlignRight)


class UpdateCheckDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.update_thread = None
        self.latest_version = None
        self.setWindowTitle("Güncelleme Kontrolü")
        self.setMinimumSize(560, 280)
        apply_dialog_window_flags(self)
        self.setStyleSheet(DIALOG_STYLE + """
            #updateHero {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #eff6ff,
                    stop:1 #f8fafc);
                border: 1px solid #dbe7f5;
                border-radius: 16px;
            }
            #updateHeroIcon {
                background: #2563eb;
                color: white;
                border-radius: 18px;
                font-size: 17px;
                font-weight: 800;
                min-width: 36px;
                max-width: 36px;
                min-height: 36px;
                max-height: 36px;
            }
            #updateEyebrow {
                color: #2563eb;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 0.8px;
                text-transform: uppercase;
            }
            #updateTitle {
                color: #0f172a;
                font-size: 20px;
                font-weight: 800;
            }
            #updateSubtitle {
                color: #475569;
                font-size: 12px;
                line-height: 1.4em;
            }
            #updateVersionPill {
                background: rgba(15, 23, 42, 0.05);
                color: #1e293b;
                border: 1px solid rgba(148, 163, 184, 0.35);
                border-radius: 999px;
                padding: 6px 11px;
                font-size: 11px;
                font-weight: 700;
            }
            #updateStatusCard {
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 14px;
            }
            #updateStatusBadge {
                background: #dbeafe;
                color: #1d4ed8;
                border-radius: 999px;
                padding: 4px 10px;
                font-size: 11px;
                font-weight: 700;
            }
            #updateStatusLabel {
                color: #0f172a;
                font-size: 14px;
                font-weight: 600;
                line-height: 1.45em;
            }
            #updateHintLabel {
                color: #64748b;
                font-size: 12px;
                line-height: 1.4em;
            }
            QPushButton#updatePrimaryBtn {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 18px;
                font-size: 13px;
                font-weight: 700;
                min-height: 20px;
            }
            QPushButton#updatePrimaryBtn:hover {
                background-color: #1d4ed8;
            }
            QPushButton#updatePrimaryBtn:pressed {
                background-color: #1e40af;
            }
            QPushButton#updateGhostBtn {
                background: #ffffff;
                color: #0f172a;
                border: 1px solid #cbd5e1;
                border-radius: 10px;
                padding: 10px 16px;
                font-size: 13px;
                font-weight: 600;
                min-height: 20px;
            }
            QPushButton#updateGhostBtn:hover {
                background: #f8fafc;
                border-color: #94a3b8;
            }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        hero = QFrame()
        hero.setObjectName("updateHero")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(18, 16, 18, 16)
        hero_layout.setSpacing(10)

        hero_top = QHBoxLayout()
        hero_top.setSpacing(12)

        hero_icon = QLabel("⟳")
        hero_icon.setObjectName("updateHeroIcon")
        hero_icon.setAlignment(Qt.AlignCenter)
        hero_top.addWidget(hero_icon, alignment=Qt.AlignTop)

        hero_text = QVBoxLayout()
        hero_text.setSpacing(3)

        eyebrow = QLabel("Sürüm Denetimi")
        eyebrow.setObjectName("updateEyebrow")
        hero_text.addWidget(eyebrow)

        title = QLabel("Güncelleme Kontrolü")
        title.setObjectName("updateTitle")
        hero_text.addWidget(title)

        subtitle = QLabel("Güncel sürümü çevrim içi olarak denetleyin ve gerekiyorsa güncelleme sayfasına geçin.")
        subtitle.setObjectName("updateSubtitle")
        subtitle.setWordWrap(True)
        hero_text.addWidget(subtitle)

        hero_top.addLayout(hero_text, 1)

        version_pill = QLabel(f"Sürüm {CURRENT_VERSION}")
        version_pill.setObjectName("updateVersionPill")
        hero_top.addWidget(version_pill, alignment=Qt.AlignTop | Qt.AlignRight)
        hero_layout.addLayout(hero_top)

        status_card = QFrame()
        status_card.setObjectName("updateStatusCard")
        status_layout = QVBoxLayout(status_card)
        status_layout.setContentsMargins(16, 14, 16, 14)
        status_layout.setSpacing(8)

        self.status_badge = QLabel("Hazır")
        self.status_badge.setObjectName("updateStatusBadge")
        status_layout.addWidget(self.status_badge, alignment=Qt.AlignLeft)

        self.status = QLabel("Güncel sürümü denetlemek için Kontrol Et düğmesine basın.")
        self.status.setObjectName("updateStatusLabel")
        self.status.setWordWrap(True)
        status_layout.addWidget(self.status)

        self.new_version_label = QLabel("")
        self.new_version_label.setStyleSheet("color:#1d4ed8; font-size:13px; font-weight:800;")
        self.new_version_label.hide()
        status_layout.addWidget(self.new_version_label)

        helper = QLabel("Sürüm ayrıntıları ve indirme bağlantıları güncelleme sayfasında yayımlanır.")
        helper.setObjectName("updateHintLabel")
        helper.setWordWrap(True)
        status_layout.addWidget(helper)

        root.addWidget(hero)
        root.addWidget(status_card)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        self.check_btn = QPushButton("Kontrol Et")
        self.check_btn.setObjectName("updatePrimaryBtn")
        self.check_btn.clicked.connect(self.run_check)
        self.open_btn = QPushButton("Güncelleme Sayfası")
        self.open_btn.setObjectName("updateGhostBtn")
        self.open_btn.clicked.connect(lambda: webbrowser.open(UPDATE_PAGE_URL))
        self.open_btn.hide()
        close_btn = QPushButton("Kapat")
        close_btn.setObjectName("updateGhostBtn")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(self.check_btn)
        btn_row.addWidget(self.open_btn)
        btn_row.addStretch()
        btn_row.addWidget(close_btn)
        root.addLayout(btn_row)

    def run_check(self):
        self.check_btn.setEnabled(False)
        self.open_btn.hide()
        self.new_version_label.hide()
        self.status_badge.setText("Kontrol ediliyor")
        self.status.setText("Sürüm bilgisi çevrim içi olarak sorgulanıyor. Bu işlem birkaç saniye sürebilir.")

        self.update_thread = UpdateCheckThread(timeout_seconds=10, parent=self)
        self.update_thread.updateAvailable.connect(self.on_update_available)
        self.update_thread.noUpdateAvailable.connect(self.on_no_update)
        self.update_thread.errorOccurred.connect(self.on_error)
        self.update_thread.finished.connect(self.on_check_finished)
        self.update_thread.start()

    def on_update_available(self, latest_version):
        self.latest_version = latest_version
        self.status_badge.setText("Yeni sürüm")
        self.status.setText("Daha yeni bir sürüm bulundu. Güncelleme sayfasından ayrıntıları inceleyebilirsiniz.")
        self.new_version_label.setText(f"Yeni Sürüm: {latest_version}")
        self.new_version_label.show()
        self.open_btn.show()

    def on_no_update(self):
        self.status_badge.setText("Güncel")
        self.status.setText("Uygulamanızın sürümü güncel görünüyor.")
        self.new_version_label.hide()
        self.open_btn.hide()

    def on_error(self, error_message):
        self.status_badge.setText("Bağlantı sorunu")
        self.status.setText(error_message)
        self.new_version_label.hide()
        self.open_btn.hide()

    def on_check_finished(self):
        self.check_btn.setEnabled(True)


class UpdateHistoryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Güncelleme Geçmişi")
        self.setMinimumSize(700, 520)
        apply_dialog_window_flags(self)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)
        title = QLabel("Güncelleme Geçmişi")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #1f2937;")
        layout.addWidget(title)
        text = QTextEdit()
        text.setReadOnly(True)
        text.setHtml(
            f"""
            <h3 style="color:#2563eb;">Ceza KurMat'ik Güncelleme Geçmişi</h3>
            <h4>v1.7 - 14 Aralık 2026</h4>
            <ul>
              <li><b>2313 sayılı Kanuna Muhalefet</b> başlığı altında 23/4, 23/5-1. cümle ve 23/5-2. cümle suçları, ilgili ceza sınırları ve ayrı temel hüküm metinleriyle eklendi.</li>
              <li>Yeni suçların temel metinleri <b>Hüküm Metinlerini Değiştir</b>, ceza varsayılanları ise <b>Ceza Sürelerini Değiştir</b> bölümüyle uyumlu hale getirildi; 37/1 atfı ve yaş küçüklüğünde fail sıfatı dönüşümü desteklendi.</li>
              <li><b>Kasten Öldürme</b> teşebbüs metnindeki <b>zarar veya tehlikenin ağırlığı</b> ifadesi <b>zarar ve tehlikenin ağırlığı</b> olarak düzeltildi.</li>
              <li>Adli para cezasının taksitlendirilmesine ilişkin hüküm metinlerinde <b>hapse çevrilebileceği</b> ifadesi <b>hapse çevrileceği</b> olarak düzeltildi.</li>
            </ul>
            <h4>v1.6 - 15 Eylül 2026</h4>
            <ul>
              <li>Çoklu hüküm akışında birden fazla sanık için <b>Cezada Mahsup</b> yeniden seçildiğinde metnin <b>Sanıkların</b> öznesiyle kurulması sağlandı; adli süreçteki çocukla birlikte veya birden fazla çocukla kurulan mahsup metinlerinde de çoğul/karma özne dönüşümü güçlendirildi.</li>
              <li><b>Erteleme Yapma</b> bölümünde tekrar suç işlemeyeceği kanaatine ilişkin ret gerekçesi, pişmanlık anlatımındaki mantık hatası giderilerek <b>yargılama sürecindeki davranışları</b> esas alınacak şekilde düzeltildi.</li>
              <li><b>HAGB Yapma</b> ve <b>Erteleme Yapma</b> bölümlerinde birden fazla ret gerekçesi seçildiğinde ayrı ayrı hükümler yerine tek bir hüküm kurulması sağlandı; ceza miktarı bulunan birleşimlerde <b>gözetilerek ve ... anlaşılmakla</b>, kişilik değerlendirmesi içeren birleşimlerde ise <b>hususları birlikte değerlendirildiğinde</b> biçiminde anlamlı cümle akışı oluşturuldu.</li>
              <li>HAGB ret gerekçelerinde denetim süresi içinde yeniden suç işleme ve önceki kasıtlı mahkûmiyet gibi bağımsız olguların <b>ayrıca ... anlaşılmakla</b> kalıbıyla birleştirilmesi sağlandı; birleşik HAGB ve erteleme metinleri <b>Hüküm Metinlerini Değiştir</b> bölümüne eklendi.</li>
              <li><b>Kasten Öldürme</b> hükümlerinde müebbet yaptırım adları <b>müebbet hapis cezası</b> ve <b>ağırlaştırılmış müebbet hapis cezası</b> olarak düzeltildi; ortak hükümlerdeki süre aralıklarının üst sınırdan gelmesi ve teşebbüs metnindeki suç adının kalın gösterilmemesi sağlandı.</li>
              <li><b>Dolandırıcılık</b> formunda <b>Temizle</b> işleminin 158/1 bentlerini, menfaatin iki katı hesaplama tutarını, hesap sonucunu ve geçici kritik bent verilerini eksiksiz sıfırlaması sağlandı.</li>
            </ul>
            <h4>v1.5 - 11 Eylül 2026</h4>
            <ul>
              <li><b>UDF Kopyala</b> çıktısında paragraf genel sol girintisi sıfırlanarak tab durağı 1,5 cetvel hizasına yaklaştırıldı; satır başında tab sonrası oluşan gereksiz boşluk temizlendi.</li>
              <li><b>Seçenek Yaptırımlar</b> sonrası <b>Hak Yoksunluğu</b> seçildiğinde sonuç cezanın adli para cezası olduğuna dair TCK 53/1 kontrol uyarısı eklendi.</li>
              <li><b>Erteleme</b> ile <b>Hak Yoksunluğu</b> birlikte seçildiğinde gösterilen TCK 53/4 uyarısı sonuç hapis cezasının 1 yıl veya altında olması şartına bağlandı.</li>
              <li>Ana ekran başlığı olan <b>Ceza Hükmü Kurma Sistemi</b> metninin boyutu <b>Hüküm Metni Önizleme</b> başlığıyla eşitlendi.</li>
              <li>Hüküm metinlerinde <b>takdiren</b>, <b>teşdiden</b>, <b>takdiren ve tercihen</b> ile <b>teşdiden ve tercihen</b> ifadelerinin gereksiz bold görünümü kaldırıldı.</li>
              <li><b>Hüküm Özeti</b> metninde <b>Cumhuriyet Başsavcılığına gönderilmesine,</b> ibaresinin tamamının bold görünmesi sağlandı.</li>
            </ul>
            <h4>v1.4 - 10 Eylül 2026</h4>
            <ul>
              <li><b>Adli Kontrol</b> hükümleri <b>Hüküm Metinlerini Değiştir</b> ekranında tam metin halinde düzenlenebilir hale getirildi; teknik şablon kodları kaldırılarak yalnız yaş küçüklüğü dönüşüm alanları korundu.</li>
              <li><b>Tutukluluk Devam Kararı</b> ve <b>Hükmen Tutukluluk Kararı</b> akışlarına <b>Hüküm Özeti</b> metni eklendi ve bu metin şablon düzenleme sistemine bağlandı.</li>
              <li><b>Erteleme</b> hükmünde TCK 51/3 denetim süresi sonuç hapis cezasına göre dinamik hesaplanır hale getirildi; süre 1 yıldan az ve 3 yıldan fazla olmayacak şekilde hüküm metnine bold olarak yansıtıldı.</li>
            </ul>
            <h4>v1.3 - 8 Eylül 2026</h4>
            <ul>
              <li><b>Hükmü Sabitle</b> özelliği eklendi; aynı dosyada birden fazla suç veya aynı suçtan birden fazla hüküm kurulması desteklendi.</li>
              <li>Sabitleme sonrası aynı suç formunun yeni hüküm için yeniden kullanılabilmesi sağlandı; kullanıcı başka suça geçmek zorunda kalmadan ikinci hüküm kurabilir hale geldi.</li>
              <li><b>Son Sabiti Sil</b> davranışı geliştirildi; son sabit hüküm kaldırıldığında silinen hükmün form seçimleri ve ceza değerleri geri yüklenir hale getirildi.</li>
              <li>Çoklu hükümlerde dosya-bazlı hükümler ayrıştırıldı; <b>Kanun Yolları</b> ve <b>Kolluğa Bildirim</b> tek kez gelecek şekilde düzenlendi.</li>
              <li>Sanık ve adli süreçteki çocuk birlikte yer aldığında <b>Cezada Mahsup</b> metninin birleşik özneyle kurulması sağlandı.</li>
              <li><b>Eşya Müsaderesi</b> ve <b>İhbar Bildirimi</b> metinlerinde çoklu hüküm kaynaklı yinelenen <b>a)</b>, <b>b)</b> etiketleri düzeltilerek harf sıralaması baştan oluşturulur hale getirildi.</li>
              <li>Çoklu hüküm akışında <b>Koruma Tedbirleri</b>, <b>Cezada Mahsup</b>, <b>Eşya Müsaderesi</b>, <b>İhbar Bildirimi</b>, <b>Kolluğa Bildirim</b> ve <b>Kanun Yolları</b> sıralaması yeniden düzenlendi.</li>
            </ul>
            <h4>v1.2 - 7 Eylül 2026</h4>
            <ul>
              <li><b>Yaş Küçüklüğü</b> hükümleri 7593 sayılı Kanun sonrası akışa göre geliştirildi; TCK 31/4 uygulamasında gerekçe metinleri mavi vurguyla açık yazılır hale getirildi.</li>
              <li><b>Kasten Öldürme</b> formunda Yaş Küçüklüğü alanındaki <b>Suç Tarihi</b> ve <b>Yaş Grubu</b> seçenekleri ayrı çerçeveler içinde daha düzenli gösterilecek şekilde yenilendi.</li>
              <li>Çocuk HAGB metnine 5395 sayılı Kanun'un 23/3 maddesi kapsamındaki zararın azlığı ibaresi eklendi; <b>Yönlendirme Tedbirleri (R.G 18.08.2026)</b> bölümü oluşturuldu.</li>
              <li>HAGB yönlendirme tedbirlerinde sosyal/toplumsal hizmetler, dijital risklerden korunma, kitap ve kütüphane, çevre temizliği ve bağımlılık tedbirleri 20 saat esaslı hüküm metinleriyle eklendi.</li>
              <li>Çocuk HAGB metninde CMK m.231/8 yönünden yükümlülük bulunmadığı satırı korundu; seçilen yönlendirme tedbirinin HAGB ihtarından sonra ayrı satır olarak gelmesi sağlandı.</li>
              <li><b>Hüküm Metinlerini Değiştir</b> ekranındaki rich text düzenleme akışı iyileştirildi; bold/italik düzenleme ve HTML etiketlerinin kayıtta bozulmaması için doğrulama güçlendirildi.</li>
              <li><b>Hüküm Oluştur</b> çıktısının başındaki sabit <b>HÜKÜM</b> başlığı kaldırılarak metnin doğrudan hüküm maddeleriyle başlaması sağlandı.</li>
            </ul>
            <h4>v1.1 - 27 Temmuz 2026</h4>
            <ul>
              <li><b>Koruma Tedbirleri</b> hüküm metninde <b>Tekerrür</b>den sonra ve <b>Cezada Mahsup</b>un hemen üzerinde yer alacak şekilde düzenlendi; <b>Cezada Mahsup</b> ile <b>Eşya Müsaderesi</b> arasındaki sıra sabitlendi ve Koruma Tedbirleri metinlerinin numaralandırmaya dahil olması sağlandı.</li>
              <li><b>Kasten Yaralama</b> formunda <b>TCK 87/4</b> uygulamasının bağımsız temel suç metni olarak kurulması sağlandı; suç adı <b>kasten yaralama sonucu ölüme neden olma</b> olarak düzenlendi, 87/4 altına alt alta <b>86/1'lik yaralama</b> ve <b>86/3'lük yaralama</b> taban seçimi eklendi, madde atfının seçime göre <b>87/4-1. cümle</b> veya <b>87/4-2. cümle</b> olarak kurulması ve 04.06.2025 tarihli değişiklik öncesi/sonrası ceza aralıklarının hüküm akışına bağlanması sağlandı.</li>
              <li><b>Dolandırıcılık</b> formuna TCK <b>158/4</b> indirimi eklendi; 157 ve 158 kapsamındaki suçlarda 158/3 uygulamasından sonra hüküm akışına girerek hüküm metni düzenleme sistemiyle uyumlu çalışması sağlandı.</li>
              <li>Yaş küçüklüğü uygulanan hallerde fail sıfatı dönüşümleri <b>adli süreçteki çocuk</b> terminolojisine göre güncellendi; eski özelleştirilmiş şablonlarda kalan ifadeler için geriye dönük dönüşüm desteği eklendi.</li>
              <li><b>7593 sayılı Kanun</b> ile TCK 31/2 ve 31/3 yaş küçüklüğü hükümlerinde yapılan 18.08.2026 yürürlük tarihli değişiklikler eklendi; kasten öldürme ile kasten yaralama 87/2 ve 87/4 kapsamındaki TCK 31/4 seçenekleri hüküm ve hesap akışına bağlandı.</li>
            </ul>
            <h4>v1.0.9 - 7 Temmuz 2026</h4>
            <ul>
              <li>Kasten Yaralama 86/3, 87/1 ve 87/2; Taksirle Yaralama 89/2-89/3; Kişiyi Hürriyetinden Yoksun Kılma 109/3; Yağma 149/1 ve Mala Zarar Verme 152/1 alt seçeneklerinde ilgili bent kodlarının görünmesi sağlandı.</li>
              <li>Mala Zarar Verme 152/1'de hangi bent seçilirse seçilsin temel suç adının <b>nitelikli mala zarar verme</b> olarak kurulması sağlandı; seçilen bentlere ilişkin madde atıfları korunmaya devam edildi.</li>
              <li>Tam sayı kat artırımlarında hüküm metni dili sadeleştirildi; <b>1 kat oranında artırım</b> yerine <b>1 kat artırım</b> yazımı uygulanırken kesirli oranların yazımı korundu.</li>
              <li>Kişiyi Hürriyetinden Yoksun Kılma, Tehdit, Genel Güvenliğin Kasten Tehlikeye Sokulması ve Dolandırıcılık kapsamındaki değişiklik/ek fıkra uyarılarının yalnız ilgili fıkra veya alt seçeneklerde gösterilmesi sağlandı.</li>
              <li>Kasten Yaralama, Kasten Öldürme, Cinsel Taciz, HAGB ve adli kontrol uyarılarında yaş küçüklüğü seçimine bağlı sanık/adli süreçteki çocuk anlatım dönüşümleri iyileştirildi.</li>
              <li>152/1, 109/3, 149/1 ve benzeri bentli yapılarda görünen seçenek metni ile hüküm metnine giden iç değerler ayrıştırılarak parantezli bent kodlarının hüküm cümlelerine gereksiz şekilde karışması önlendi.</li>
              <li><b>Görevi Kötüye Kullanma (TCK 257)</b> suçu eklendi; 257/1 ve 257/2 temel fıkraları mevcut hüküm kalıbına uygun şekilde yapılandırıldı.</li>
              <li>Hak yoksunluğu metinlerinde birden fazla seçenek seçildiğinde gereksiz <b>a)</b>, <b>b)</b> ayrımı kaldırıldı; <b>TCK 53/5</b> için <b>53/1-e</b> ve <b>53/1-a</b> alt seçimi eklendi.</li>
              <li><b>Görevi Kötüye Kullanma</b> suçunda hak yoksunluğu seçildiğinde <b>TCK 53/1</b> ile birlikte <b>TCK 53/5</b> seçeneğinin varsayılan olarak gelmesi sağlandı.</li>
              <li><b>Kasten Öldürme</b> formunda uygulanamayan Seçenek Yaptırımlar, HAGB ve Erteleme kontrolleri kaldırıldı; takdiri indirim uygulanmaması metnindeki bold yazım standardı düzeltildi.</li>
              <li>Göçmen Kaçakçılığı, Uyuşturucu Ticareti ve Kullanmak İçin Uyuşturucu formlarında <b>Takdiri İndirim Uygulanmasın</b> seçeneğinin hüküm metnine düşmemesine neden olan özel form akışı düzeltildi.</li>
            </ul>
            <h4>v1.0.8 - 2 Temmuz 2026</h4>
            <ul>
              <li>Yüksek gün değerleriyle yapılan indirimlerde oluşan ay ve gün hesaplama hataları giderildi.</li>
              <li>Kesirli indirimlerde sonucun bir gün fazla çıkmasına neden olan ödünç alma hatası düzeltildi.</li>
              <li>Serbest kesir oranlarında hapis ve adli para cezasının bir gün eksik hesaplanmasına yol açan kayan nokta sapmaları kesin kesir hesabıyla giderildi.</li>
              <li>Yüksek ay değerlerinin yıllara çevrilmeden korunmasına ilişkin mevcut CezaMatik hesaplama kuralı sürdürüldü.</li>
            </ul>
            <h4>v1.0.7 - 30 Haziran 2026</h4>
            <ul>
              <li>Olası kastın varsayılan indirim oranı TCK 21/2'deki kanuni alt sınır olan <b>1/3</b> olarak düzeltildi ve <b>Oranları Değiştir</b> sistemiyle uyumlu hale getirildi.</li>
              <li>Özel üst sınır öngörülmeyen TCK 102/2, 103/2, 188/3 ve 188/7 hükümlerinde temel hapis cezası üst sınırı TCK 49'a uygun olarak <b>20 yıl</b> şeklinde düzeltildi.</li>
              <li>TCK 192/3 etkin pişmanlık metni sanık ve adli süreçteki çocuk anlatımına uyumlu hale getirildi; uyuşturucu metinlerindeki yazım yanlışları giderildi.</li>
              <li><b>Seçenek Yaptırımlar</b> bölümündeki günlük adli para tutarına 20, 100 ve 500 TL seçeneklerinin yanında serbest tutar girişi eklendi; hazır ve serbest tutarlar arasında uyumlu geçiş sağlandı.</li>
              <li>Karşılıksız yararlanmada TCK 168/5 uygulaması cezanın üçte birine kadar indirilmesi esasına uygun olarak <b>2/3 indirim</b> şeklinde düzeltildi; TCK 79/3-1. cümledeki varsayılan artırım oranı <b>1/4</b> olarak güncellendi.</li>
              <li>Ceza hesaplama motorunda yüksek ay değerleriyle yapılan artırım ve indirimlerin CezaMatik hesaplama esasına uygun sonuç vermesi sağlandı.</li>
              <li>Seçimlik adli para cezası desteği; ilgili yaralama, tehdit, hakaret, mala zarar verme, taksirle yaralama, konut dokunulmazlığı, resmi belgede yalan beyan ve 6136 sayılı Kanun kapsamındaki suçlara genişletildi.</li>
              <li>Adli para cezalarının kanuni alt sınırları ve zorunlu/seçimlik yaptırım yapıları gözden geçirildi; TCK 79, 125, 133, 154, 155, 156, 157, 158 ve 165 kapsamındaki ceza verileri düzeltildi.</li>
              <li>Nitelikli hal bentlerinin gösterimi, aynı fıkra içindeki çoklu seçimlerin hesaplanması ve hüküm metinlerindeki madde atıfları yeniden düzenlendi.</li>
              <li>Hırsızlık, dolandırıcılık, hakaret, tehdit, taksirle yaralama, mala zarar verme, karşılıksız yararlanma ve bedelsiz senedi kullanma suçlarına ait temel suç ve nitelikli hal cümleleri iyileştirildi.</li>
              <li><b>Hüküm Metinlerini Değiştir</b>, <b>Ceza Sürelerini Değiştir</b> ve <b>Oranları Değiştir</b> özelleştirmelerinin uygulama güncellense veya farklı bir klasöre taşınsa da korunması sağlandı.</li>
            </ul>
            <h4>v1.0.6 - 21 Haziran 2026</h4>
            <ul>
              <li>Seçimlik adli para cezası bulunan haller için <b>APC seç</b> altyapısı eklendi; Kasten Yaralama 86/2 için hapis cezasının gün karşılığına otomatik dönüşüm sağlandı.</li>
              <li><b>Banka veya Kredi Kartlarının Kötüye Kullanılması (TCK 245)</b> suçu eklendi; 245/1, 245/2 ve 245/3 temel fıkraları ile 245/1'e özgü TCK 245/5 delaletiyle etkin pişmanlık metin akışı tanımlandı.</li>
              <li><b>Görevi Yaptırmamak İçin Direnme (TCK 265)</b> suçu eklendi; 265/1 ve 265/2 temel fıkraları ile 265/3 ve 265/4 kapsamındaki nitelikli haller tek fıkra mantığına uygun şekilde yapılandırıldı.</li>
            </ul>
            <h4>v1.0.5 - 7 Haziran 2026</h4>
            <ul>
              <li><b>6136 sayılı Kanuna Muhalefet</b> suçları; ilgili fıkralar, suç tarihi seçenekleri, lehe kanun uygulamaları, nitelikli haller ve Ek Madde 5 düzenlemesiyle birlikte eklendi.</li>
              <li><b>Hükümlü veya Tutuklunun Kaçması (TCK 292)</b> suçu; cebir/tehdit işleniş şekilleri, 292/3 nitelikli halleri ve TCK 293 özel etkin pişmanlık düzenlemesiyle eklendi.</li>
              <li><b>Kasten Öldürme</b> formuna olası kast eklendi; olası kast sonrasında ortak hükümlerin oluşan ceza türü ve miktarı üzerinden doğru biçimde uygulanması ve teşebbüse bağlı suç tarihi/lehe kanun akışı sağlandı.</li>
              <li>Kasten Öldürme formundaki <b>haksız tahrik</b> seçenekleri, değişiklik uyarıları ve ağırlaştırılmış müebbet/müebbet ceza hesaplamaları geliştirildi.</li>
              <li><b>Resmi Belgede Sahtecilik</b> formuna TCK 210/1 delalet seçeneği eklendi; TCK 211 uygulaması hukuki ilişkiye dayanan alacağın ispatı ve gerçek bir durumun belgelenmesi amaçlarına göre ayrıldı.</li>
              <li><b>Adli Para Cezası</b> günlük tutarında hazır seçeneklerin yanında serbest miktar girişi ve seçimler arasında uyumlu geçiş desteği eklendi.</li>
              <li><b>Seçenek Yaptırımlar</b>, <b>Hak Yoksunluğu</b> ve <b>Erteleme</b> birlikte seçildiğinde TCK 53/4 kapsamında bilgilendirici uyarı gösterilmesi sağlandı.</li>
              <li><b>İhbar Bildirimi</b> ve <b>Eşya Müsaderesi</b> seçeneklerine aynı metinden birden fazla ekleme, geri kaldırma ve metinleri tek madde altında harflerle sıralama özelliği eklendi.</li>
              <li>Yeni ve değiştirilen suçlara ait metinler <b>Hüküm Metinlerini Değiştir</b> sistemiyle entegre edildi; suç adları, madde atıfları ve nitelikli hal anlatımları iyileştirildi.</li>
            </ul>
            <h4>v1.0.4 - 18 Nisan 2026</h4>
            <ul>
              <li><b>Seçenek Yaptırımlar</b> bölümüne <b>Uygulama</b> alanı eklendi; <b>Ceza Miktarı</b>, <b>Suçlunun Kişiliği</b> ve <b>Hapis Tercih Edilmesi</b> seçeneklerine özel metin üretimi tanımlandı.</li>
              <li><b>HAGB</b> ve <b>Erteleme</b> metinleri güncellendi; yaş küçüklüğü seçimiyle uyumlu dönüşüm, mavi vurgular ve ihtar satırları yeniden düzenlendi.</li>
              <li><b>Koruma Tedbirleri</b> altında tutukluluk/adli kontrol metin akışı genişletildi; devam/uygulama ayrımı, itiraz ve ihtar metinleri standardize edildi.</li>
              <li>Hırsızlık suçunda <b>TCK 142</b> akışı yeniden düzenlendi: <b>Nitelikli Hırsızlık (142)</b> tek fıkra altında çoklu alt bent seçimi, başlıklandırma ve dinamik ceza varsayılanı eklendi.</li>
              <li><b>Hüküm Metinlerini Değiştir</b> ekranında Tüm Modüller açılır listesi iyileştirildi (satır boşlukları ve görünür seçenek sayısı dengelendi).</li>
            </ul>
            <h4>v1.0.3 - 10 Mart 2026</h4>
            <ul>
              <li>Diğer Hükümler alanına <b>Kazanılmış hak</b> bölümü eklendi (İstinaf/Temyiz alt seçenekleri, varsayılan İstinaf).</li>
              <li>Kazanılmış hak metin üretimi CMK 283/1 akışına bağlandı; sonuç ceza bilgisi hapis + adli para cezası ile otomatik oluşturuluyor.</li>
              <li>Diğer Hükümler sıralama önceliği güncellendi; Kazanılmış hak bölümü Seçenek Yaptırımlar'ın üstüne sabitlendi.</li>
              <li>Hüküm Metni Önizleme sürükle-bırak listesine drop indicator, otomatik kaydırma ve bırakma sonrası hafif görsel yerleşim geri bildirimi eklendi.</li>
            </ul>
            <h4>v1.0.2 - 09 Mart 2026</h4>
            <ul>
              <li>Template/placeholder eşleştirme katmanı güçlendirildi; <code>{'{...}'}</code> ve <code>[...]</code> token varyantları birlikte çözümleniyor.</li>
              <li>Hüküm üretiminde çözülmemiş token kalırsa form fallback metnine otomatik düşme iyileştirildi.</li>
              <li>Karşılıksız Yararlanma (163/1-2-3) temel suç metinleri UTF-8 ve şablon akışı açısından yeniden düzenlendi.</li>
              <li>Auto-seed ile gelen jenerik şablonların form fallback metniyle terfi edilmesi sağlandı.</li>
            </ul>
            <h4>v1.0.1 - 07 Mart 2026</h4>
            <ul>
              <li>Dolandırıcılık formunda etkin pişmanlık metin üretimi ve akış çakışması düzeltildi.</li>
              <li>Menfaatin iki katı hesap modülü başlığı güncellendi ve 158/1 kritik bent notu başlığa eklendi.</li>
              <li>158/1 bent seçim listesine (158/1-a ... 158/1-l) fıkra kodları eklendi.</li>
              <li>Hak Yoksunluğu seçildiğinde TCK 53/1 varsayılan olarak otomatik seçili hale getirildi.</li>
            </ul>
            <h4>v1.0.0 - 01 Mart 2026</h4>
            <ul>
              <li>İlk Sürüm.</li>
              <li>Programın temel yapısının kurulduğu sürümdür.</li>
            </ul>
            <p><i>Yeni sürümlerde bu liste düzenli olarak genişletilecektir.</i></p>
            """
        )
        layout.addWidget(text)
        btn = QPushButton("Kapat")
        btn.setObjectName("secondary")
        btn.clicked.connect(self.accept)
        layout.addWidget(btn, alignment=Qt.AlignRight)


class FlowLayout(QLayout):
    """Satır kırarak öğeleri akışta yerleştiren basit layout."""
    def __init__(self, parent=None, margin=0, hspacing=6, vspacing=6):
        super().__init__(parent)
        self._items = []
        self._hspacing = hspacing
        self._vspacing = vspacing
        self.setContentsMargins(margin, margin, margin, margin)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def takeAt(self, index):
        if 0 <= index < len(self._items):
            return self._items.pop(index)
        return None

    def expandingDirections(self):
        return Qt.Orientations(Qt.Orientation(0))

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._do_layout(QRect(0, 0, width, 0), True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._do_layout(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize(0, 0)
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        m = self.contentsMargins()
        size += QSize(m.left() + m.right(), m.top() + m.bottom())
        return size

    def _do_layout(self, rect, test_only):
        x = rect.x()
        y = rect.y()
        line_height = 0
        for item in self._items:
            w = item.widget()
            space_x = self._hspacing
            space_y = self._vspacing
            next_x = x + item.sizeHint().width() + space_x
            if next_x - space_x > rect.right() and line_height > 0:
                x = rect.x()
                y = y + line_height + space_y
                next_x = x + item.sizeHint().width() + space_x
                line_height = 0
            if not test_only:
                item.setGeometry(QRect(QPoint(x, y), item.sizeHint()))
            x = next_x
            line_height = max(line_height, item.sizeHint().height())
        return y + line_height - rect.y()


class TemplateManagerDialog(QDialog):
    """Hüküm Metinlerini Değiştir - Şablon yönetim ekranı."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.registry = get_registry()
        self._editable_widgets = []
        self._current_template_id = None
        self._active_editor = None

        self.setWindowTitle("Hüküm Metinlerini Değiştir")
        self.setMinimumSize(1220, 700)
        apply_dialog_window_flags(self)
        self.setStyleSheet(DIALOG_STYLE)

        self._build_ui()
        self._load_table()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(10)

        top = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Şablon ara (modül/grup/başlık/metin)")
        self.module_combo = NoWheelComboBox()
        self.module_combo.setObjectName("moduleFilterCombo")
        self.module_combo.setMinimumWidth(180)
        self.module_combo.setMaxVisibleItems(16)
        self.module_combo.addItem("Tüm Modüller", "")
        self.only_custom_cb = QCheckBox("Sadece özelleştirilmişler")
        self.reset_all_btn = QPushButton("Tüm Varsayılan Metinlere Dön")
        self.export_btn = QPushButton("Özelleştirmeleri Dışa Aktar")
        self.import_btn = QPushButton("Özelleştirmeleri İçe Aktar")
        self.close_btn = QPushButton("Kapat")
        self.close_btn.setObjectName("secondary")
        top.addWidget(self.search_edit, 3)
        top.addWidget(self.module_combo, 1)
        top.addWidget(self.only_custom_cb, 1)
        top.addWidget(self.export_btn)
        top.addWidget(self.import_btn)
        top.addWidget(self.reset_all_btn)
        top.addStretch()
        top.addWidget(self.close_btn)
        root.addLayout(top)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        root.addWidget(splitter, 1)

        # Sol: tablo
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(
            ["Modül", "Grup", "Şablon Adı", "ID", "Durum", "Son Güncelleme", "Eylem"]
        )
        header = self.table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(QHeaderView.Interactive)  # Kullanıcı sütunları elle büyütüp küçültebilsin
        header.setMinimumSectionSize(90)

        # Başlangıç genişlikleri (kullanıcı sonradan değiştirebilir)
        self.table.setColumnWidth(0, 170)  # Modül
        self.table.setColumnWidth(1, 170)  # Grup
        self.table.setColumnWidth(2, 220)  # Şablon Adı
        self.table.setColumnWidth(3, 180)  # ID (gizli)
        self.table.setColumnWidth(4, 130)  # Durum
        self.table.setColumnWidth(5, 170)  # Son Güncelleme
        self.table.setColumnWidth(6, 160)  # Eylem
        self.table.setColumnHidden(3, True)  # ID varsayılan gizli; Şablon Adı alanını genişlet
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        left_layout.addWidget(self.table)
        left_widget.setMinimumWidth(560)
        splitter.addWidget(left_widget)

        # Sağ: editör + önizleme
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        self.current_title = QLabel("Şablon seçiniz")
        self.current_title.setStyleSheet("font-size:16px; font-weight:700; color:#1e3a8a;")
        right_layout.addWidget(self.current_title)

        # WYSIWYG araç çubuğu (etiket yazmadan biçimlendirme)
        format_row = QHBoxLayout()
        format_row.addWidget(QLabel("Biçim:"))
        self.bold_btn = QPushButton("B")
        self.bold_btn.setObjectName("templateToolbarBtn")
        self.bold_btn.setToolTip("Seçili metni kalın yap")
        self.bold_btn.setFixedWidth(34)
        bold_font = self.bold_btn.font()
        bold_font.setBold(True)
        self.bold_btn.setFont(bold_font)
        self.italic_btn = QPushButton("I")
        self.italic_btn.setObjectName("templateToolbarBtn")
        self.italic_btn.setToolTip("Seçili metni italik yap")
        self.italic_btn.setFixedWidth(34)
        italic_font = self.italic_btn.font()
        italic_font.setItalic(True)
        self.italic_btn.setFont(italic_font)
        self.color_btn = QPushButton("Renk                      ▼")
        self.color_btn.setObjectName("templateColorBtn")
        self.color_btn.setToolTip("Seçili metnin rengini değiştir")
        self.color_btn.setFixedWidth(90)
        self.color_menu = QMenu(self)
        self._build_color_menu()
        self._update_color_button_style("", "Renk")
        format_row.addWidget(self.bold_btn)
        format_row.addWidget(self.italic_btn)
        format_row.addWidget(self.color_btn)
        format_row.addStretch()
        right_layout.addLayout(format_row)

        self.editor_scroll = QScrollArea()
        self.editor_scroll.setWidgetResizable(True)
        self.editor_container = QWidget()
        self.editor_layout = QVBoxLayout(self.editor_container)
        self.editor_layout.setContentsMargins(8, 8, 8, 8)
        self.editor_layout.setSpacing(6)
        self.editor_scroll.setWidget(self.editor_container)
        right_layout.addWidget(self.editor_scroll, 2)

        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        right_layout.addWidget(self.preview, 1)
        right_widget.setMinimumWidth(520)
        right_widget.setMaximumWidth(760)

        btn_row = QHBoxLayout()
        self.save_btn = QPushButton("Kaydet")
        self.reset_btn = QPushButton("Seçili Şablonu Varsayılana Döndür")
        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(self.reset_btn)
        btn_row.addStretch()
        right_layout.addLayout(btn_row)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([620, 580])

        self.search_edit.textChanged.connect(self._load_table)
        self.module_combo.currentIndexChanged.connect(self._load_table)
        self.only_custom_cb.stateChanged.connect(self._load_table)
        self.table.itemSelectionChanged.connect(self._on_table_select)
        self.save_btn.clicked.connect(self._save_current)
        self.reset_btn.clicked.connect(self._reset_current)
        self.reset_all_btn.clicked.connect(self._reset_all)
        self.export_btn.clicked.connect(self._export_overrides)
        self.import_btn.clicked.connect(self._import_overrides)
        self.close_btn.clicked.connect(self.accept)
        self.bold_btn.clicked.connect(self._apply_bold_to_selection)
        self.italic_btn.clicked.connect(self._apply_italic_to_selection)
        self.color_btn.clicked.connect(self._show_color_menu)

        self.bold_shortcut = QShortcut(QKeySequence("Ctrl+B"), self)
        self.bold_shortcut.activated.connect(self._apply_bold_to_selection)
        self.italic_shortcut = QShortcut(QKeySequence("Ctrl+I"), self)
        self.italic_shortcut.activated.connect(self._apply_italic_to_selection)

    def _iter_filtered_templates(self):
        search = self.search_edit.text().strip().lower()
        mod = self.module_combo.currentData()
        only_custom = self.only_custom_cb.isChecked()
        all_items = self._deduplicate_templates(self.registry.list_templates())
        for rec in all_items:
            if str(rec.template_id or "").startswith("yagma/base/"):
                continue
            if mod and rec.module != mod:
                continue
            if only_custom and not self.registry.is_customized(rec.template_id):
                continue
            hay = f"{rec.module} {rec.group} {rec.title} {rec.template_id} {self.registry.get_text(rec.template_id)}".lower()
            if search and search not in hay:
                continue
            yield rec

    def _template_base_id(self, template_id):
        tid = str(template_id or "")
        parts = tid.split("/")
        if parts and parts[-1].startswith("v") and parts[-1][1:].isdigit():
            return "/".join(parts[:-1])
        return tid

    def _template_version(self, template_id):
        parts = str(template_id or "").split("/")
        if parts and parts[-1].startswith("v") and parts[-1][1:].isdigit():
            return int(parts[-1][1:])
        return 0

    def _normalize_template_text(self, text):
        t = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
        t = t.replace("<br/>", "<br>").replace("<br />", "<br>")
        t = " ".join(t.split())
        return t.strip()

    def _deduplicate_templates(self, items):
        """Aynı base template'in birebir aynı v1/v2 içeriklerini tekilleştir."""
        chosen = {}
        for rec in items:
            base_id = self._template_base_id(rec.template_id)
            text_norm = self._normalize_template_text(self.registry.get_text(rec.template_id))
            key = (base_id, text_norm)

            current = chosen.get(key)
            if current is None:
                chosen[key] = rec
                continue

            # Öncelik: özelleştirilmiş > daha yüksek versiyon
            cur_custom = self.registry.is_customized(current.template_id)
            new_custom = self.registry.is_customized(rec.template_id)
            if new_custom and not cur_custom:
                chosen[key] = rec
                continue
            if new_custom == cur_custom:
                if self._template_version(rec.template_id) > self._template_version(current.template_id):
                    chosen[key] = rec

        return sorted(chosen.values(), key=lambda x: (x.module, x.group, x.title, x.template_id))

    def _load_table(self):
        # module filtresini doldur
        cur_mod = self.module_combo.currentData()
        mods = sorted({r.module for r in self._deduplicate_templates(self.registry.list_templates())})
        self.module_combo.blockSignals(True)
        self.module_combo.clear()
        self.module_combo.addItem("Tüm Modüller", "")
        for m in mods:
            self.module_combo.addItem(m, m)
        if cur_mod:
            idx = self.module_combo.findData(cur_mod)
            if idx >= 0:
                self.module_combo.setCurrentIndex(idx)
        self.module_combo.blockSignals(False)

        rows = list(self._iter_filtered_templates())
        self.table.setRowCount(len(rows))
        for i, rec in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(rec.module))
            self.table.setItem(i, 1, QTableWidgetItem(rec.group))
            self.table.setItem(i, 2, QTableWidgetItem(rec.title))
            self.table.setItem(i, 3, QTableWidgetItem(rec.template_id))
            status = "Özelleştirilmiş" if self.registry.is_customized(rec.template_id) else "Varsayılan"
            self.table.setItem(i, 4, QTableWidgetItem(status))
            self.table.setItem(i, 5, QTableWidgetItem(self.registry.last_updated(rec.template_id)))
            action_item = QTableWidgetItem("Düzenle / Önizle / Sıfırla")
            action_item.setForeground(QColor("#2563eb"))
            self.table.setItem(i, 6, action_item)

        if rows:
            self.table.selectRow(0)
        else:
            self._clear_editor()

    def _clear_editor(self):
        self._current_template_id = None
        self._active_editor = None
        self.current_title.setText("Şablon seçiniz")
        self.preview.clear()
        self._editable_widgets = []
        while self.editor_layout.count():
            it = self.editor_layout.takeAt(0)
            w = it.widget()
            if w is not None:
                w.deleteLater()

    def _on_table_select(self):
        items = self.table.selectedItems()
        if not items:
            return
        row = items[0].row()
        tid_item = self.table.item(row, 3)
        if not tid_item:
            return
        template_id = tid_item.text()
        rec = self.registry.get_record(template_id)
        if not rec:
            return
        self._current_template_id = template_id
        self.current_title.setText(f"{rec.title}  ({template_id})")

        # Segmentli editör (satır içi akış): kilitli alanlar chip, açık alanlar input
        while self.editor_layout.count():
            it = self.editor_layout.takeAt(0)
            w = it.widget()
            if w is not None:
                w.deleteLater()

        self._editable_widgets = []
        self._active_editor = None
        flow_host = QWidget()
        flow = FlowLayout(flow_host, margin=2, hspacing=6, vspacing=8)
        flow_host.setLayout(flow)
        segments = self.registry.to_segments(template_id)
        for seg in segments:
            editable = seg.get("editable") == "true"
            txt = seg.get("text", "")
            if editable:
                if not self._has_visible_editable_text(txt):
                    self._editable_widgets.append((seg, None))
                    continue
                edit = QTextEdit()
                edit.setAcceptRichText(True)
                edit.setHtml(self._fragment_to_editor_html(txt))
                edit.setMinimumHeight(34)
                edit.setMinimumWidth(220)
                edit.setLineWrapMode(QTextEdit.WidgetWidth)
                edit.setWordWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
                edit.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
                edit.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
                # Çok uzun metinlerde sağ panelin taşarak tabloyu ezmesini engelle.
                pref = max(220, min(520, 8 * max(1, len(txt))))
                edit.setFixedWidth(pref)
                edit.setStyleSheet(
                    "QTextEdit { background:#ffffff; border:1px solid #cbd5e1; border-radius:8px; padding:6px 8px; color:#1f2937; }"
                )
                edit.textChanged.connect(lambda e=edit: self._on_segment_editor_text_changed(e))
                edit.installEventFilter(self)
                self._auto_resize_segment_editor(edit)
                edit.document().setModified(False)
                flow.addWidget(edit)
                self._editable_widgets.append((seg, edit))
            else:
                chip = QLabel(txt if txt else " ")
                chip.setWordWrap(False)
                chip.setStyleSheet(
                    "QLabel { background:#edf2f7; color:#334155; border:1px solid #cbd5e1; border-radius:8px; padding:6px 8px; font-weight:600; }"
                )
                chip.setToolTip("Kilitli alan: değiştirilemez")
                flow.addWidget(chip)

        hint = QLabel("Gri çerçeveli alanlar kilitlidir. Beyaz alanlar düzenlenebilir.")
        hint.setStyleSheet("color:#64748b; font-size:12px;")
        self.editor_layout.addWidget(hint)
        self.editor_layout.addWidget(flow_host)
        self.editor_layout.addStretch()
        self._resize_all_segment_editors()
        self._refresh_preview()

    def _on_segment_editor_text_changed(self, editor):
        self._auto_resize_segment_editor(editor)
        self._refresh_preview()

    def _has_visible_editable_text(self, text):
        plain = re.sub(r"<br\s*/?>", " ", str(text or ""), flags=re.IGNORECASE)
        plain = re.sub(r"</?b>", "", plain, flags=re.IGNORECASE)
        plain = html.unescape(plain).replace("\xa0", " ")
        return bool(plain.strip())

    def eventFilter(self, obj, event):
        try:
            if event.type() == QEvent.FocusIn:
                for _, editor in getattr(self, "_editable_widgets", []):
                    if obj is editor:
                        self._active_editor = editor
                        break
        except Exception:
            pass
        return super().eventFilter(obj, event)

    def _target_editor(self):
        for _, editor in getattr(self, "_editable_widgets", []):
            if editor is None:
                continue
            if editor.hasFocus():
                return editor
        if self._active_editor is not None:
            return self._active_editor
        if self._editable_widgets:
            for _, editor in self._editable_widgets:
                if editor is not None:
                    return editor
        return None

    def _with_editor_selection(self, fn, require_selection=True):
        editor = self._target_editor()
        if editor is None:
            QMessageBox.information(self, "Bilgi", "Önce düzenlenebilir bir metin alanı seçiniz.")
            return
        cursor = editor.textCursor()
        if require_selection and not cursor.hasSelection():
            QMessageBox.information(self, "Bilgi", "Önce metin seçiniz.")
            return
        fn(editor, cursor)
        editor.setFocus()
        self._refresh_preview()

    def _selection_all_matches(self, cursor, predicate):
        start = cursor.selectionStart()
        end = cursor.selectionEnd()
        block = cursor.document().findBlock(start)
        has_text = False
        while block.isValid() and block.position() < end:
            it = block.begin()
            while not it.atEnd():
                fragment = it.fragment()
                if fragment.isValid():
                    frag_start = fragment.position()
                    frag_end = frag_start + fragment.length()
                    if frag_end > start and frag_start < end and fragment.text().strip():
                        has_text = True
                        if not predicate(fragment.charFormat()):
                            return False
                it += 1
            block = block.next()
        return has_text

    def _apply_bold_to_selection(self):
        def _apply(editor, cursor):
            fmt = QTextCharFormat()
            all_bold = self._selection_all_matches(cursor, lambda char_fmt: char_fmt.fontWeight() >= QFont.Bold)
            fmt.setFontWeight(QFont.Normal if all_bold else QFont.Bold)
            cursor.mergeCharFormat(fmt)
            editor.mergeCurrentCharFormat(fmt)
            editor.setTextCursor(cursor)
            self._auto_resize_segment_editor(editor)
        self._with_editor_selection(_apply, require_selection=True)

    def _apply_italic_to_selection(self):
        def _apply(editor, cursor):
            fmt = QTextCharFormat()
            all_italic = self._selection_all_matches(cursor, lambda char_fmt: char_fmt.fontItalic())
            fmt.setFontItalic(not all_italic)
            cursor.mergeCharFormat(fmt)
            editor.mergeCurrentCharFormat(fmt)
            editor.setTextCursor(cursor)
            self._auto_resize_segment_editor(editor)
        self._with_editor_selection(_apply, require_selection=True)

    def _build_color_menu(self):
        self.color_menu.clear()
        colors = [
            ("Mavi", "#2563eb"),
            ("Kırmızı", "#dc2626"),
            ("Siyah", "#111827"),
            ("Yeşil", "#16a34a"),
            ("Turuncu", "#ea580c"),
            ("Rengi kaldır", "__clear__"),
        ]
        for label, color_value in colors:
            action = self.color_menu.addAction(label)
            action.triggered.connect(lambda checked=False, c=color_value, l=label: self._apply_color_selection(c, l))

    def _show_color_menu(self):
        self.color_menu.exec(self.color_btn.mapToGlobal(QPoint(0, self.color_btn.height())))

    def _apply_color_selection(self, color_value, label):
        if not color_value:
            self._update_color_button_style("", "Renk")
            return

        def _apply(editor, cursor):
            fmt = QTextCharFormat()
            if color_value == "__clear__":
                fmt.clearForeground()
            else:
                fmt.setForeground(QColor(str(color_value)))
            cursor.mergeCharFormat(fmt)
            editor.mergeCurrentCharFormat(fmt)
            editor.setTextCursor(cursor)
            self._auto_resize_segment_editor(editor)

        self._with_editor_selection(_apply, require_selection=True)
        if color_value == "__clear__":
            self._update_color_button_style("", "Renk")
        else:
            self._update_color_button_style(str(color_value), label)

    def _update_color_button_style(self, color_value, label):
        spacing = max(2, 10 - len(str(label or "")))
        self.color_btn.setText(f"{label}{' ' * spacing}▼")
        if color_value:
            self.color_btn.setStyleSheet(
                "QPushButton#templateColorBtn {"
                "background-color:#f8fafc;"
                f"color:{color_value};"
                f"border:2px solid {color_value};"
                "border-radius:6px;"
                "padding:4px 8px;"
                "font-size:12px;"
                "font-weight:800;"
                "min-height:18px;"
                "}"
                "QPushButton#templateColorBtn:hover { background-color:#ffffff; }"
            )
        else:
            self.color_btn.setStyleSheet("")

    def _insert_line_break_tag(self):
        def _apply(editor, cursor):
            cursor.insertBlock()
            editor.setTextCursor(cursor)
            self._auto_resize_segment_editor(editor)
        self._with_editor_selection(_apply, require_selection=False)

    def _fragment_to_editor_html(self, text):
        raw = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
        normalized = raw.replace("<br/>", "<br>").replace("<br />", "<br>")
        token_map = {
            "<b>": "__B_OPEN__",
            "</b>": "__B_CLOSE__",
            "<i>": "__I_OPEN__",
            "</i>": "__I_CLOSE__",
            "<br>": "__BR__",
        }
        span_tokens = {}
        for idx, match in enumerate(
            re.finditer(r"<span\s+style=[\"']color:\s*(#[0-9a-fA-F]{3,6})\s*;?[\"']\s*>", normalized, re.IGNORECASE)
        ):
            token = f"__SPAN_COLOR_OPEN_{idx}__"
            span_tokens[token] = f'<span style="color: {match.group(1)};">'
            normalized = normalized.replace(match.group(0), token, 1)
        normalized = normalized.replace("</span>", "__SPAN_CLOSE__")
        for src, token in token_map.items():
            normalized = normalized.replace(src, token)
        safe = html.escape(normalized, quote=False).replace("\n", "<br>")
        for token, tag in span_tokens.items():
            safe = safe.replace(token, tag)
        safe = safe.replace("__SPAN_CLOSE__", "</span>")
        for src, token in token_map.items():
            safe = safe.replace(token, src)
        return f'<div style="white-space: pre-wrap;">{safe}</div>'

    def _editor_to_fragment(self, editor):
        if not editor:
            return ""

        pieces = []
        block = editor.document().begin()
        first_block = True
        while block.isValid():
            if not first_block:
                pieces.append("<br>")
            first_block = False

            it = block.begin()
            while not it.atEnd():
                fragment = it.fragment()
                if fragment.isValid():
                    text = fragment.text().replace("\u2028", "\n").replace("\u2029", "\n")
                    safe_text = html.escape(text, quote=False).replace("\n", "<br>")
                    if safe_text:
                        rendered_piece = safe_text
                        if fragment.charFormat().fontWeight() >= QFont.Bold:
                            rendered_piece = f"<b>{rendered_piece}</b>"
                        if fragment.charFormat().fontItalic():
                            rendered_piece = f"<i>{rendered_piece}</i>"
                        brush = fragment.charFormat().foreground()
                        try:
                            if brush.style() != Qt.NoBrush:
                                color_name = brush.color().name()
                                rendered_piece = f'<span style="color: {color_name};">{rendered_piece}</span>'
                        except Exception:
                            pass
                        pieces.append(rendered_piece)
                it += 1
            block = block.next()

        result = "".join(pieces)
        result = result.replace("<br><br><br>", "<br><br>")
        return result

    def _merge_fragment_with_formatting_edges(self, original_text, rendered_text):
        original = str(original_text or "")
        rendered = str(rendered_text or "")

        # Yalnız biçim etiketi içeren parçaları aynen koru.
        if original.strip() and re.fullmatch(r"(?:\s*(?:</?[bi]>|<br\s*/?>)\s*)+", original, flags=re.IGNORECASE):
            return original

        prefix = ""
        suffix = ""

        m_prefix = re.match(r"^((?:\s*(?:</?[bi]>|<br\s*/?>)\s*)+)", original, flags=re.IGNORECASE)
        if m_prefix:
            prefix = m_prefix.group(1)

        m_suffix = re.search(r"((?:\s*(?:</?[bi]>|<br\s*/?>)\s*)+)$", original, flags=re.IGNORECASE)
        if m_suffix:
            suffix = m_suffix.group(1)

        if rendered.strip():
            return f"{prefix}{rendered}{suffix}"
        return f"{prefix}{suffix}"

    def _auto_resize_segment_editor(self, editor):
        """Önce yana büyüt; sınır dolunca aşağı doğru büyüt."""
        if not editor:
            return
        fm = editor.fontMetrics()
        text = editor.toPlainText() or ""
        desired_w = fm.horizontalAdvance(text + "  ") + 30
        desired_w = max(220, min(self._segment_editor_max_width(), desired_w))
        editor.setFixedWidth(desired_w)

        # Genişlik sınırında satır kırılıp yükseklik artsın.
        editor.document().setTextWidth(max(1, editor.viewport().width()))
        doc_h = editor.document().size().height()
        desired_h = int(max(34, min(260, doc_h + 16)))
        editor.setFixedHeight(desired_h)

    def _segment_editor_max_width(self):
        """Editörlerin yatayda büyüyebileceği üst sınır (mevcut çerçeveye göre)."""
        try:
            vp = self.editor_scroll.viewport().width()
            return min(520, max(260, vp - 70))
        except Exception:
            return 520

    def _resize_all_segment_editors(self):
        for _, editor in getattr(self, "_editable_widgets", []):
            if editor is None:
                continue
            self._auto_resize_segment_editor(editor)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._resize_all_segment_editors()

    def _build_current_text(self) -> str:
        if not self._current_template_id:
            return ""
        segments = self.registry.to_segments(self._current_template_id)
        editable_idx = 0
        for seg in segments:
            if seg.get("editable") == "true":
                if editable_idx < len(self._editable_widgets):
                    original_text = self._editable_widgets[editable_idx][0].get("text", "")
                    editor = self._editable_widgets[editable_idx][1]
                    if editor is None:
                        seg["text"] = original_text
                        editable_idx += 1
                        continue
                    if not editor.document().isModified():
                        seg["text"] = original_text
                    else:
                        rendered_text = self._editor_to_fragment(editor)
                        seg["text"] = self._merge_fragment_with_formatting_edges(original_text, rendered_text)
                editable_idx += 1
        return self.registry.from_segments(segments)

    def _format_template_preview_text(self, text):
        import re

        rendered = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
        bold_tokens = [
            "{suc_adi}", "[suc_adi]", "{suc_ifadesi}", "[SUC_IFADESI]",
            "{ceza_metni}", "[CEZA_METNI]", "{yeni_ceza_metni}", "[YENI_CEZA_METNI]",
            "{teşdit_varsa}", "{tesdit_varsa}", "[TEŞDİT]", "[TESDIT]",
        ]
        for token in bold_tokens:
            rendered = rendered.replace(token, f"<b>{token}</b>")

        rendered = re.sub(r"(?i)<b>\s*<b>", "<b>", rendered)
        rendered = re.sub(r"(?i)</b>\s*</b>", "</b>", rendered)

        phrases = sorted(
            [name.strip().lower() for name in suc_tanimlari.keys() if isinstance(name, str) and name.strip()],
            key=len,
            reverse=True,
        )
        if phrases:
            chunks = re.split(r"(<[^>]+>)", rendered)
            for i, chunk in enumerate(chunks):
                if i % 2 == 1:
                    continue
                updated = chunk
                for phrase in phrases:
                    patt = re.compile(rf"(?<!\w)({re.escape(phrase)})(?!\w)", re.IGNORECASE)
                    updated = patt.sub(lambda m: f"<b>{m.group(1)}</b>", updated)
                chunks[i] = updated
            rendered = "".join(chunks)

        return rendered.replace("\n", "<br>")

    def _refresh_preview(self):
        text = self._build_current_text()
        self.preview.setHtml(self._format_template_preview_text(text))

    def _validate_current(self):
        if not self._current_template_id:
            return
        text = self._build_current_text()
        ok, msg = self.registry.validate_override(self._current_template_id, text)
        if ok:
            QMessageBox.information(self, "Doğrulama", "Şablon geçerli.")
        else:
            QMessageBox.warning(self, "Doğrulama Hatası", msg)

    def _save_current(self):
        if not self._current_template_id:
            return
        text = self._build_current_text()
        ok, msg = self.registry.set_override(self._current_template_id, text)
        if ok:
            QMessageBox.information(self, "Kaydet", "Değişiklik kaydedildi.")
            self.registry.load()
            self._load_table()
        else:
            QMessageBox.warning(self, "Kaydetme Hatası", msg)

    def _reset_current(self):
        if not self._current_template_id:
            return
        ans = ask_yes_no(
            self,
            "Onay",
            "Seçili şablon varsayılana döndürülsün mü?",
        )
        if ans != QMessageBox.Yes:
            return
        self.registry.reset_template(self._current_template_id)
        self.registry.load()
        self._load_table()

    def _reset_all(self):
        ans = ask_yes_no(
            self,
            "Tüm metinleri varsayılana döndür?",
            "Yaptığınız tüm metin özelleştirmeleri silinecek ve uygulama varsayılan metinlere dönecek. "
            "Bu işlem geri alınamaz.",
        )
        if ans != QMessageBox.Yes:
            return
        self.registry.reset_all()
        QMessageBox.information(self, "Tamamlandı", "Tüm metinler varsayılan haline döndürüldü.")
        self.registry.load()
        self._load_table()

    def _export_overrides(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Özelleştirmeleri Dışa Aktar", "template_overrides.json", "JSON (*.json)"
        )
        if not path:
            return
        self.registry.export_overrides(Path(path))
        QMessageBox.information(self, "Dışa Aktarım", "Özelleştirmeler dışa aktarıldı.")

    def _import_overrides(self):
        path, _ = QFileDialog.getOpenFileName(self, "Özelleştirmeleri İçe Aktar", "", "JSON (*.json)")
        if not path:
            return
        applied, errors = self.registry.import_overrides(Path(path))
        self.registry.load()
        self._load_table()
        if errors:
            QMessageBox.warning(
                self,
                "İçe Aktarım",
                f"{applied} şablon aktarıldı.\nHatalar:\n" + "\n".join(errors[:10]),
            )
        else:
            QMessageBox.information(self, "İçe Aktarım", f"{applied} şablon aktarıldı.")


class PenaltyDurationManagerDialog(QDialog):
    """Ceza Sürelerini Değiştir - tüm suç/fıkra alt sınır yönetimi."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.registry = get_penalty_duration_registry()
        self._row_keys = []

        self.setWindowTitle("Ceza Sürelerini Değiştir")
        self.setMinimumSize(1260, 720)
        apply_dialog_window_flags(self)
        self.setStyleSheet(EDITABLE_TABLE_DIALOG_STYLE)

        self._build_ui()
        self._load_table()

    def _build_ui(self):
        root = QVBoxLayout(self)
        top = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Suç/fıkra ara")
        self.only_custom_cb = QCheckBox("Sadece özelleştirilmişler")
        self.export_csv_btn = QPushButton("CSV Çıktısı Al")
        self.export_btn = QPushButton("Dışa Aktar (JSON)")
        self.import_btn = QPushButton("İçe Aktar (JSON)")
        self.reset_all_btn = QPushButton("Tüm Varsayılan Sürelere Dön")
        self.close_btn = QPushButton("Kapat")
        self.close_btn.setObjectName("secondary")

        top.addWidget(self.search_edit, 2)
        top.addWidget(self.only_custom_cb)
        top.addWidget(self.export_csv_btn)
        top.addWidget(self.export_btn)
        top.addWidget(self.import_btn)
        top.addWidget(self.reset_all_btn)
        top.addStretch()
        top.addWidget(self.close_btn)
        root.addLayout(top)

        self.table = QTableWidget(0, 12)
        self.table.setHorizontalHeaderLabels(
            [
                "Suç",
                "Fıkra",
                "Fıkra Adı",
                "Yıl",
                "Ay",
                "Gün",
                "Adli Para (Gün)",
                "Varsayılan Yıl/Ay/Gün",
                "Varsayılan Adli Para",
                "Özel Kural",
                "Durum",
                "Son Güncelleme",
            ]
        )
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Interactive)
        header.setMinimumSectionSize(80)
        self.table.setColumnWidth(0, 180)
        self.table.setColumnWidth(1, 90)
        self.table.setColumnWidth(2, 330)
        self.table.setColumnWidth(3, 70)
        self.table.setColumnWidth(4, 70)
        self.table.setColumnWidth(5, 70)
        self.table.setColumnWidth(6, 120)
        self.table.setColumnWidth(7, 140)
        self.table.setColumnWidth(8, 140)
        self.table.setColumnWidth(9, 280)
        self.table.setColumnWidth(10, 130)
        self.table.setColumnWidth(11, 160)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.verticalHeader().setDefaultSectionSize(32)
        self.table.verticalHeader().setMinimumSectionSize(32)
        root.addWidget(self.table, 1)

        bottom = QHBoxLayout()
        self.save_btn = QPushButton("Kaydet")
        self.reset_selected_btn = QPushButton("Seçili Satırı Varsayılana Döndür")
        bottom.addWidget(self.save_btn)
        bottom.addWidget(self.reset_selected_btn)
        bottom.addStretch()
        root.addLayout(bottom)

        self.search_edit.textChanged.connect(self._load_table)
        self.only_custom_cb.stateChanged.connect(self._load_table)
        self.save_btn.clicked.connect(self._save_table)
        self.reset_selected_btn.clicked.connect(self._reset_selected)
        self.reset_all_btn.clicked.connect(self._reset_all)
        self.export_csv_btn.clicked.connect(self._export_csv)
        self.export_btn.clicked.connect(self._export_json)
        self.import_btn.clicked.connect(self._import_json)
        self.close_btn.clicked.connect(self.accept)

    def _row_matches(self, row, search: str) -> bool:
        if not search:
            return True
        hay = f"{row.crime_name} {row.article_code} {row.article_label}".lower()
        return search in hay

    def _load_table(self):
        rows = self.registry.list_rows()
        search = self.search_edit.text().strip().lower()
        only_custom = self.only_custom_cb.isChecked()
        rows = [r for r in rows if self._row_matches(r, search)]
        if only_custom:
            rows = [r for r in rows if r.customized]

        self.table.setRowCount(len(rows))
        self._row_keys = []
        for i, r in enumerate(rows):
            self._row_keys.append((r.crime_name, r.article_code))
            self.table.setItem(i, 0, QTableWidgetItem(r.crime_name))
            self.table.setItem(i, 1, QTableWidgetItem(r.article_code))
            label_item = QTableWidgetItem(r.article_label)
            if r.special_rule_note:
                label_item.setToolTip(r.special_rule_note)
                label_item.setBackground(QColor("#FFF8E1"))
            self.table.setItem(i, 2, label_item)

            year_item = QTableWidgetItem(str(r.year))
            month_item = QTableWidgetItem(str(r.month))
            day_item = QTableWidgetItem(str(r.day))
            fine_item = QTableWidgetItem(str(r.fine_days))
            for item in (year_item, month_item, day_item, fine_item):
                item.setTextAlignment(Qt.AlignCenter)

            self.table.setItem(i, 3, year_item)
            self.table.setItem(i, 4, month_item)
            self.table.setItem(i, 5, day_item)
            self.table.setItem(i, 6, fine_item)
            self.table.setItem(i, 7, QTableWidgetItem(f"{r.default_year}/{r.default_month}/{r.default_day}"))
            self.table.setItem(i, 8, QTableWidgetItem(str(r.default_fine_days)))
            special_item = QTableWidgetItem(r.special_rule_note)
            if r.special_rule_note:
                special_item.setBackground(QColor("#FFF8E1"))
            self.table.setItem(i, 9, special_item)
            self.table.setItem(i, 10, QTableWidgetItem("Özelleştirilmiş" if r.customized else "Varsayılan"))
            self.table.setItem(i, 11, QTableWidgetItem(r.updated_at))

            if not r.editable:
                for col in (3, 4, 5, 6):
                    item = self.table.item(i, col)
                    if item:
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                        item.setBackground(QColor("#F3F4F6"))

        for col in (0, 1, 2, 7, 8, 9, 10, 11):
            for row in range(self.table.rowCount()):
                it = self.table.item(row, col)
                if it:
                    it.setFlags(it.flags() & ~Qt.ItemIsEditable)

    def _to_int(self, text, default=0):
        try:
            return int(str(text).strip())
        except Exception:
            return default

    def _save_table(self):
        for row in range(self.table.rowCount()):
            crime_name, article_code = self._row_keys[row]
            if not self.registry.is_editable_key(crime_name, article_code):
                continue
            year = self._to_int(self.table.item(row, 3).text(), 0)
            month = self._to_int(self.table.item(row, 4).text(), 0)
            day = self._to_int(self.table.item(row, 5).text(), 0)
            fine_days = self._to_int(self.table.item(row, 6).text(), 0)
            self.registry.set_duration(crime_name, article_code, year, month, day, fine_days)
        self._load_table()
        QMessageBox.information(self, "Ceza Süreleri", "Değişiklikler kaydedildi.")

    def _reset_selected(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._row_keys):
            QMessageBox.warning(self, "Uyarı", "Lütfen bir satır seçin.")
            return
        crime_name, article_code = self._row_keys[row]
        if not self.registry.is_editable_key(crime_name, article_code):
            QMessageBox.information(self, "Bilgi", "Bu satır bilgilendirme amaçlıdır.")
            return
        self.registry.reset_duration(crime_name, article_code)
        self._load_table()

    def _reset_all(self):
        reply = ask_yes_no(
            self,
            "Onay",
            "Tüm ceza sürelerini varsayılana döndürmek istiyor musunuz?",
        )
        if reply != QMessageBox.Yes:
            return
        self.registry.reset_all()
        self._load_table()
        QMessageBox.information(self, "Ceza Süreleri", "Tüm süreler varsayılana döndürüldü.")

    def _export_csv(self):
        out_path, _ = QFileDialog.getSaveFileName(
            self, "CSV Çıktısı Al", "ceza_sureleri.csv", "CSV Dosyası (*.csv)"
        )
        if not out_path:
            return
        self.registry.export_csv(Path(out_path))
        QMessageBox.information(self, "Ceza Süreleri", "CSV çıktısı oluşturuldu.")

    def _export_json(self):
        out_path, _ = QFileDialog.getSaveFileName(
            self, "Dışa Aktar", "ceza_sureleri_overrides.json", "JSON Dosyası (*.json)"
        )
        if not out_path:
            return
        self.registry.export_overrides(Path(out_path))
        QMessageBox.information(self, "Ceza Süreleri", "Özelleştirmeler dışa aktarıldı.")

    def _import_json(self):
        in_path, _ = QFileDialog.getOpenFileName(
            self, "İçe Aktar", "", "JSON Dosyası (*.json)"
        )
        if not in_path:
            return
        applied = self.registry.import_overrides(Path(in_path))
        self._load_table()
        QMessageBox.information(self, "Ceza Süreleri", f"{applied} kayıt içe aktarıldı.")


class PenaltyRatioManagerDialog(QDialog):
    """Oranları Değiştir - tüm suç oranlarını merkezi yönetim ekranı."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.registry = get_penalty_ratio_registry()
        self._row_keys = []

        self.setWindowTitle("Oranları Değiştir")
        self.setMinimumSize(1220, 700)
        apply_dialog_window_flags(self)
        self.setStyleSheet(EDITABLE_TABLE_DIALOG_STYLE)

        self._build_ui()
        self._load_table()

    def _build_ui(self):
        root = QVBoxLayout(self)
        top = QHBoxLayout()

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Suç/kod/açıklama ara")
        self.only_custom_cb = QCheckBox("Sadece özelleştirilmişler")
        self.export_csv_btn = QPushButton("CSV Çıktısı Al")
        self.export_btn = QPushButton("Dışa Aktar (JSON)")
        self.import_btn = QPushButton("İçe Aktar (JSON)")
        self.reset_all_btn = QPushButton("Tüm Varsayılan Oranlara Dön")
        self.close_btn = QPushButton("Kapat")
        self.close_btn.setObjectName("secondary")

        top.addWidget(self.search_edit, 2)
        top.addWidget(self.only_custom_cb)
        top.addWidget(self.export_csv_btn)
        top.addWidget(self.export_btn)
        top.addWidget(self.import_btn)
        top.addWidget(self.reset_all_btn)
        top.addStretch()
        top.addWidget(self.close_btn)
        root.addLayout(top)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(
            [
                "Suç",
                "Kod",
                "Açıklama",
                "Oran",
                "Varsayılan Oran",
                "Durum",
                "Son Güncelleme",
            ]
        )
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Interactive)
        header.setMinimumSectionSize(80)
        self.table.setColumnWidth(0, 240)
        self.table.setColumnWidth(1, 230)
        self.table.setColumnWidth(2, 370)
        self.table.setColumnWidth(3, 120)
        self.table.setColumnWidth(4, 140)
        self.table.setColumnWidth(5, 140)
        self.table.setColumnWidth(6, 170)
        self.table.setColumnHidden(1, True)  # Kod sütunu görünmesin
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.verticalHeader().setDefaultSectionSize(32)
        self.table.verticalHeader().setMinimumSectionSize(32)
        root.addWidget(self.table, 1)

        bottom = QHBoxLayout()
        self.save_btn = QPushButton("Kaydet")
        self.reset_selected_btn = QPushButton("Seçili Satırı Varsayılana Döndür")
        bottom.addWidget(self.save_btn)
        bottom.addWidget(self.reset_selected_btn)
        bottom.addStretch()
        root.addLayout(bottom)

        self.search_edit.textChanged.connect(self._load_table)
        self.only_custom_cb.stateChanged.connect(self._load_table)
        self.save_btn.clicked.connect(self._save_table)
        self.reset_selected_btn.clicked.connect(self._reset_selected)
        self.reset_all_btn.clicked.connect(self._reset_all)
        self.export_csv_btn.clicked.connect(self._export_csv)
        self.export_btn.clicked.connect(self._export_json)
        self.import_btn.clicked.connect(self._import_json)
        self.close_btn.clicked.connect(self.accept)

    def _row_matches(self, row, search: str) -> bool:
        if not search:
            return True
        hay = f"{row.crime_name} {self._display_ratio_code(row.ratio_code)} {row.ratio_label}".lower()
        return search in hay

    def _display_ratio_code(self, ratio_code: str) -> str:
        code = str(ratio_code or "")
        if ":" not in code:
            return code
        prefix, rest = code.split(":", 1)
        mapping = {
            "common": "ortak",
            "intent": "kast_taksir",
            "qualified": "nitelikli",
            "aggravated": "agirlasmis",
            "special": "ozel",
        }
        tr_prefix = mapping.get(prefix, prefix)
        return f"{tr_prefix}:{rest}"

    def _load_table(self):
        rows = self.registry.list_rows()
        search = self.search_edit.text().strip().lower()
        only_custom = self.only_custom_cb.isChecked()
        rows = [r for r in rows if self._row_matches(r, search)]
        if only_custom:
            rows = [r for r in rows if r.customized]

        self.table.setRowCount(len(rows))
        self._row_keys = []
        for i, r in enumerate(rows):
            self._row_keys.append((r.crime_name, r.ratio_code))

            self.table.setItem(i, 0, QTableWidgetItem(r.crime_name))
            self.table.setItem(i, 1, QTableWidgetItem(self._display_ratio_code(r.ratio_code)))
            self.table.setItem(i, 2, QTableWidgetItem(r.ratio_label))
            ratio_item = QTableWidgetItem(r.ratio)
            ratio_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 3, ratio_item)
            default_item = QTableWidgetItem(r.default_ratio)
            default_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 4, default_item)
            self.table.setItem(i, 5, QTableWidgetItem("Özelleştirilmiş" if r.customized else "Varsayılan"))
            self.table.setItem(i, 6, QTableWidgetItem(r.updated_at))

            if not r.editable:
                item = self.table.item(i, 3)
                if item:
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                    item.setBackground(QColor("#F3F4F6"))

        for col in (0, 1, 2, 4, 5, 6):
            for row in range(self.table.rowCount()):
                it = self.table.item(row, col)
                if it:
                    it.setFlags(it.flags() & ~Qt.ItemIsEditable)

    def _save_table(self):
        for row in range(self.table.rowCount()):
            crime_name, ratio_code = self._row_keys[row]
            if not self.registry.is_editable_key(crime_name, ratio_code):
                continue
            ratio_item = self.table.item(row, 3)
            ratio_text = ratio_item.text().strip() if ratio_item else ""
            self.registry.set_ratio(crime_name, ratio_code, ratio_text)
        self._load_table()
        QMessageBox.information(self, "Oranlar", "Değişiklikler kaydedildi.")

    def _reset_selected(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._row_keys):
            QMessageBox.warning(self, "Uyarı", "Lütfen bir satır seçin.")
            return
        crime_name, ratio_code = self._row_keys[row]
        if not self.registry.is_editable_key(crime_name, ratio_code):
            QMessageBox.information(self, "Bilgi", "Bu satır bilgilendirme amaçlıdır.")
            return
        self.registry.reset_ratio(crime_name, ratio_code)
        self._load_table()

    def _reset_all(self):
        reply = ask_yes_no(
            self,
            "Onay",
            "Tüm oranları varsayılana döndürmek istiyor musunuz?",
        )
        if reply != QMessageBox.Yes:
            return
        self.registry.reset_all()
        self._load_table()
        QMessageBox.information(self, "Oranlar", "Tüm oranlar varsayılana döndürüldü.")

    def _export_csv(self):
        out_path, _ = QFileDialog.getSaveFileName(
            self, "CSV Çıktısı Al", "oranlar.csv", "CSV Dosyası (*.csv)"
        )
        if not out_path:
            return
        self.registry.export_csv(Path(out_path))
        QMessageBox.information(self, "Oranlar", "CSV çıktısı oluşturuldu.")

    def _export_json(self):
        out_path, _ = QFileDialog.getSaveFileName(
            self, "Dışa Aktar", "ratio_overrides.json", "JSON Dosyası (*.json)"
        )
        if not out_path:
            return
        self.registry.export_overrides(Path(out_path))
        QMessageBox.information(self, "Oranlar", "Özelleştirmeler dışa aktarıldı.")

    def _import_json(self):
        in_path, _ = QFileDialog.getOpenFileName(
            self, "İçe Aktar", "", "JSON Dosyası (*.json)"
        )
        if not in_path:
            return
        applied = self.registry.import_overrides(Path(in_path))
        self._load_table()
        QMessageBox.information(self, "Oranlar", f"{applied} kayıt içe aktarıldı.")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.calculator = PenaltyCalculator()
        self.penalty_history = []  # Ceza işlemlerinin geçmişi
        self.sentence_parts = []   # Hüküm parçaları
        self.fixed_judgment_blocks = []
        self.fixed_file_scoped_records = []
        self._fixed_judgment_next_id = 1
        self.active_sentence_suspended = False
        self.suspended_crime_name = ""
        self.last_file_scoped_parts = []

        
        self.setWindowTitle("Ceza Hükmü Kurma Uygulaması - Ceza KurMat'ik")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        # Modern stil uygulama
        self.setStyleSheet(self.get_modern_style())
        
        self.setup_menu_bar()
        self.init_ui()
        self.setup_connections()
        self.init_footer_bar()

    def closeEvent(self, event):
        try:
            cleanup_udf_temp_dir()
        except Exception:
            pass
        super().closeEvent(event)

    def init_footer_bar(self):
        """Pencerenin altına telif/aidiyet metnini ekle."""
        bar = QStatusBar(self)
        bar.setSizeGripEnabled(False)
        bar.setStyleSheet(
            "QStatusBar { background:#f8fafc; color:#475569; border-top:1px solid #e2e8f0; }"
            "QStatusBar::item { border: none; }"
        )
        label = QLabel("© 2026 Ceza KurMat'ik. | İshak Kocatepe (273098)")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("color:#475569; font-size:12px;")

        center = QWidget()
        center_layout = QHBoxLayout(center)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)
        center_layout.addStretch(1)
        center_layout.addWidget(label, 0, Qt.AlignCenter)
        center_layout.addStretch(1)

        bar.addWidget(center, 1)
        self.setStatusBar(bar)

    def setup_menu_bar(self):
        self.menuBar = QMenuBar(self)
        self.setMenuBar(self.menuBar)

        # Seçenekler
        options_menu = QMenu("Seçenekler", self)
        self.menuBar.addMenu(options_menu)
        self.edit_templates_action = QAction("Hüküm Metinlerini Değiştir", self)
        self.edit_penalties_action = QAction("Ceza Sürelerini Değiştir", self)
        self.edit_ratios_action = QAction("Oranları Değiştir", self)
        self.about_action = QAction("Uygulama Hakkında", self)
        self.manual_action = QAction("Kullanım Kılavuzu", self)
        self.license_action = QAction("Lisans", self)
        options_menu.addAction(self.edit_templates_action)
        options_menu.addAction(self.edit_penalties_action)
        options_menu.addAction(self.edit_ratios_action)
        options_menu.addSeparator()
        options_menu.addAction(self.about_action)
        options_menu.addAction(self.manual_action)
        options_menu.addAction(self.license_action)

        # Güncellemeler
        updates_menu = QMenu("Güncellemeler", self)
        self.menuBar.addMenu(updates_menu)
        self.update_check_action = QAction("Güncelleme Kontrolü", self)
        self.update_history_action = QAction("Güncelleme Geçmişi", self)
        updates_menu.addAction(self.update_check_action)
        updates_menu.addAction(self.update_history_action)

        # Yardım
        help_menu = QMenu("Yardım", self)
        self.menuBar.addMenu(help_menu)
        self.help_action = QAction("Yardım", self)
        help_menu.addAction(self.help_action)
        self.file_locations_action = QAction("Yedeklemeler", self)
        help_menu.addAction(self.file_locations_action)
        
    def init_ui(self):
        """Ana arayüzü oluştur"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Ana layout - yatay
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(16)
        main_layout.setContentsMargins(16, 16, 16, 16)
        
        # Sol panel - Form alanı
        self.create_left_panel(main_layout)
        
        # Sağ panel - Hüküm metni
        self.create_right_panel(main_layout)
        
        # Oranları ayarla
        main_layout.setStretch(0, 3)  # Sol panel daha geniş
        main_layout.setStretch(1, 2)  # Sağ panel daha dar

    def _extract_first_madde_no(self, crime_name: str) -> int:
        """Suç tanımındaki 'madde' alanından ilk sayıyı çıkar (örn. 'TCK 141-146' -> 141)."""
        try:
            madde = str((suc_tanimlari.get(crime_name, {}) or {}).get("madde", ""))
            m = re.search(r"\d+", madde)
            if m:
                return int(m.group(0))
        except Exception:
            pass
        return 10**9

    def _sorted_crime_names_by_madde(self):
        """Suç adlarını kanun maddesine göre sıralı döndür."""
        names = [k for k in suc_tanimlari.keys() if isinstance(k, str)]
        sorted_names = sorted(names, key=lambda n: (self._extract_first_madde_no(n), n.lower()))
        pinned = "Kasten Yaralama"
        if pinned in sorted_names:
            sorted_names.remove(pinned)
            sorted_names.insert(0, pinned)
        return sorted_names
        
    def create_left_panel(self, parent_layout):
        """Sol paneli oluştur - Form alanı"""
        left_panel = QWidget()
        left_panel.setObjectName("leftPanel")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(16)
        
        # Başlık
        title_label = QLabel("Ceza Hükmü Kurma Sistemi")
        title_label.setObjectName("mainTitle")
        left_layout.addWidget(title_label)
        
        # Suç seçimi
        crime_group = QGroupBox("Suç Türü Seçimi")
        crime_group.setObjectName("mainGroup")
        crime_group.setProperty("emphasizedSection", True)
        crime_layout = QVBoxLayout(crime_group)
        
        self.crime_combo = NoWheelComboBox()
        self.crime_combo.setObjectName("modernCombo")
        self.crime_combo.addItems(self._sorted_crime_names_by_madde())
        self.crime_combo.setMaxVisibleItems(18)
        crime_font = QFont("Segoe UI", 10)
        crime_font.setWeight(QFont.Weight.DemiBold if hasattr(QFont, "Weight") else QFont.DemiBold)
        self.crime_combo.setFont(crime_font)
        crime_layout.addWidget(self.crime_combo)
        
        left_layout.addWidget(crime_group)
        
        # Form alanı (ScrollArea)
        self.form_scroll = QScrollArea()
        self.form_scroll.setWidgetResizable(True)
        self.form_scroll.setObjectName("formScrollArea")
        
        self.form_widget = QWidget()
        self.form_layout = QVBoxLayout(self.form_widget)
        self.form_layout.setSpacing(16)
        
        self.form_scroll.setWidget(self.form_widget)
        left_layout.addWidget(self.form_scroll)
        
        # Alt butonlar
        self.create_bottom_buttons(left_layout)
        
        parent_layout.addWidget(left_panel)
        
    def create_right_panel(self, parent_layout):
        """Sağ paneli oluştur - Hüküm metni"""
        right_panel = QWidget()
        right_panel.setObjectName("rightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(10)
        
        # Başlık
        sentence_title = QLabel("Hüküm Metni Önizleme")
        sentence_title.setObjectName("sectionTitle")
        right_layout.addWidget(sentence_title)
        
        # Hüküm parçaları listesi (sürüklenebilir)
        list_row = QHBoxLayout()
        list_row.setSpacing(8)

        self.sentence_list = DragDropListWidget()
        self.sentence_list.setObjectName("sentenceList")
        self.sentence_list.itemOrderChanged.connect(self.recalculate_sentence)
        list_row.addWidget(self.sentence_list, 1)

        arrows_col = QVBoxLayout()
        arrows_col.setSpacing(8)
        arrows_col.addStretch()

        self.move_up_btn = QPushButton("▲")
        self.move_up_btn.setToolTip("Seçili hükmü yukarı taşı")
        self.move_up_btn.setFixedSize(34, 34)
        self.move_up_btn.setStyleSheet(
            "QPushButton{background:#0ea5e9;color:white;border:none;border-radius:17px;font-weight:700;}"
            "QPushButton:hover{background:#0284c7;}"
            "QPushButton:pressed{background:#0369a1;}"
        )

        self.move_down_btn = QPushButton("▼")
        self.move_down_btn.setToolTip("Seçili hükmü aşağı taşı")
        self.move_down_btn.setFixedSize(34, 34)
        self.move_down_btn.setStyleSheet(
            "QPushButton{background:#0ea5e9;color:white;border:none;border-radius:17px;font-weight:700;}"
            "QPushButton:hover{background:#0284c7;}"
            "QPushButton:pressed{background:#0369a1;}"
        )

        self.move_up_btn.clicked.connect(self.sentence_list.move_selected_up)
        self.move_down_btn.clicked.connect(self.sentence_list.move_selected_down)
        self.move_up_btn.clicked.connect(self.recalculate_sentence)
        self.move_down_btn.clicked.connect(self.recalculate_sentence)

        arrows_col.addWidget(self.move_up_btn, alignment=Qt.AlignHCenter)
        arrows_col.addWidget(self.move_down_btn, alignment=Qt.AlignHCenter)
        arrows_col.addStretch()
        list_row.addLayout(arrows_col)

        right_layout.addLayout(list_row, 3)

        info_widget = QWidget()
        info_layout = QVBoxLayout(info_widget)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(1)
        reorder_hint = QLabel("Sıralama: sürükle-bırak veya sağdaki okları kullanın.")
        reorder_hint.setStyleSheet("color:#64748b; font-size:12px;")
        info_layout.addWidget(reorder_hint)

        self.fixed_judgment_label = QLabel("Sabitlenen hüküm yok.")
        self.fixed_judgment_label.setStyleSheet("color:#475569; font-size:12px; font-weight:600;")
        self.fixed_judgment_label.setVisible(False)
        info_layout.addWidget(self.fixed_judgment_label)
        right_layout.addWidget(info_widget)
        
        # Metin önizleme alanı
        self.sentence_preview = QTextEdit()
        self.sentence_preview.setObjectName("sentencePreview")
        self.sentence_preview.setReadOnly(True)
        right_layout.addWidget(self.sentence_preview, 3)
        
        # Hüküm işlem düğmeleri
        sentence_buttons = QHBoxLayout()

        self.fix_judgment_btn = QPushButton("Hükmü Sabitle")
        self.fix_judgment_btn.setObjectName("secondaryButton")
        self.fix_judgment_btn.setToolTip("Aktif hükmü dosyaya sabitler; yeni suç seçildiğinde önceki hüküm korunur.")
        sentence_buttons.addWidget(self.fix_judgment_btn)
        
        self.generate_btn = QPushButton("Hüküm Oluştur")
        self.generate_btn.setObjectName("primaryButton")
        sentence_buttons.addWidget(self.generate_btn)
        right_layout.addLayout(sentence_buttons)
        
        parent_layout.addWidget(right_panel)
        
    def create_bottom_buttons(self, parent_layout):
        """Alt butonları oluştur"""
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        self.clear_btn = QPushButton("Temizle")
        self.clear_btn.setObjectName("dangerButton")
        
        self.exit_btn = QPushButton("Çıkış")
        self.exit_btn.setObjectName("secondaryButton")
        
        button_layout.addWidget(self.clear_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.exit_btn)
        
        parent_layout.addLayout(button_layout)
        
    def setup_connections(self):
        """Sinyal-slot bağlantılarını kur"""
        self.crime_combo.currentTextChanged.connect(self.load_crime_form)
        self.generate_btn.clicked.connect(self.generate_final_sentence)
        self.fix_judgment_btn.clicked.connect(self.toggle_fixed_judgment)
        self.clear_btn.clicked.connect(self.clear_all)
        self.exit_btn.clicked.connect(self.close)
        self.edit_templates_action.triggered.connect(self.show_edit_templates_dialog)
        self.edit_penalties_action.triggered.connect(self.show_edit_penalty_durations_dialog)
        self.edit_ratios_action.triggered.connect(self.show_edit_ratios_dialog)
        self.about_action.triggered.connect(self.show_about_dialog)
        self.manual_action.triggered.connect(self.show_manual_dialog)
        self.help_action.triggered.connect(self.show_help_dialog)
        self.file_locations_action.triggered.connect(self.show_file_locations_dialog)
        self.license_action.triggered.connect(self.show_license_dialog)
        self.update_check_action.triggered.connect(self.show_update_check_dialog)
        self.update_history_action.triggered.connect(self.show_update_history_dialog)
        
        # İlk formu yükle
        self.load_crime_form(self.crime_combo.currentText())
        # Açılışta odak combobox'ta kalmasın (mavi focus çerçevesini engeller).
        QTimer.singleShot(0, lambda: self.generate_btn.setFocus(Qt.OtherFocusReason))

    def show_edit_templates_dialog(self):
        dlg = TemplateManagerDialog(self)
        dlg.exec()

    def show_edit_penalty_durations_dialog(self):
        dlg = PenaltyDurationManagerDialog(self)
        dlg.exec()

    def show_edit_ratios_dialog(self):
        dlg = PenaltyRatioManagerDialog(self)
        dlg.exec()
        if hasattr(self, "current_form") and self.current_form:
            if hasattr(self.current_form, "reset_ratio_inputs_to_defaults"):
                self.current_form.reset_ratio_inputs_to_defaults()
            self.update_sentence_preview()

    def show_about_dialog(self):
        dlg = AboutAppDialog(self)
        dlg.exec()

    def show_manual_dialog(self):
        dlg = ManualDialog(self)
        dlg.exec()

    def show_help_dialog(self):
        dlg = HelpDialog(self)
        dlg.exec()

    def show_file_locations_dialog(self):
        dlg = FileLocationsDialog(self)
        dlg.exec()

    def show_license_dialog(self):
        dlg = LicenseDialog(self)
        dlg.exec()

    def show_update_check_dialog(self):
        dlg = UpdateCheckDialog(self)
        dlg.exec()

    def show_update_history_dialog(self):
        dlg = UpdateHistoryDialog(self)
        dlg.exec()
        
    def load_crime_form(self, crime_name):
        """Seçilen suça göre formu yükle"""
        # Önceki formu temizle
        self.clear_form_layout()
        
        if crime_name in suc_tanimlari:
            crime_data = suc_tanimlari[crime_name]
            crime_data["_crime_name"] = crime_name
            
            if crime_name == "Kasten Yaralama":
                from forms.kasten_yaralama_form import KastenYaralamaForm
                self.current_form = KastenYaralamaForm(crime_data, self.calculator)
            elif crime_name == "Tehdit":
                from forms.tehdit_form import TehditForm
                self.current_form = TehditForm(crime_data, self.calculator)
            elif crime_name == "Şantaj":
                from forms.santaj_form import SantajForm
                self.current_form = SantajForm(crime_data, self.calculator)
            elif crime_name == "Konut Dokunulmazlığının İhlali":
                from forms.konut_form import KonutForm
                self.current_form = KonutForm(crime_data, self.calculator)
            elif crime_name == "Kişiyi Hürriyetinden Yoksun Kılma":
                from forms.hurriyetten_yoksun_form import HurriyettenYoksunForm
                self.current_form = HurriyettenYoksunForm(crime_data, self.calculator)
            elif crime_name == "Hakaret":
                from forms.hakaret_form import HakaretForm
                self.current_form = HakaretForm(crime_data, self.calculator)
            elif crime_name == "Kişinin Hatırasına Hakaret":
                from forms.hatiraya_hakaret_form import HatirayaHakaretForm
                self.current_form = HatirayaHakaretForm(crime_data, self.calculator)
            elif crime_name == "Hırsızlık":
                from forms.hirsizlik_form import HirsizlikForm
                self.current_form = HirsizlikForm(crime_data, self.calculator)
            elif crime_name == "Yağma":
                from forms.yagma_form import YagmaForm
                self.current_form = YagmaForm(crime_data, self.calculator)
            elif crime_name == "Mala Zarar Verme":
                from forms.mala_zarar_form import MalaZararForm
                self.current_form = MalaZararForm(crime_data, self.calculator)
            elif crime_name == "Hakkı Olmayan Yere Tecavüz":
                from forms.hakki_olmayan_yere_tecavuz_form import HakkiOlmayanYereTecavuzForm
                self.current_form = HakkiOlmayanYereTecavuzForm(crime_data, self.calculator)
            elif crime_name == "Güveni Kötüye Kullanma":
                from forms.guveni_kotuye_kullanma_form import GuveniKotuyeKullanmaForm
                self.current_form = GuveniKotuyeKullanmaForm(crime_data, self.calculator)
            elif crime_name == "Bedelsiz Senedi Kullanma":
                from forms.bedelsiz_senet_form import BedelsizSenetForm
                self.current_form = BedelsizSenetForm(crime_data, self.calculator)
            elif crime_name == "Dolandırıcılık":
                from forms.dolandiricilik_form import DolandiricilikForm
                self.current_form = DolandiricilikForm(crime_data, self.calculator)
            elif crime_name == "Karşılıksız Yararlanma":
                from forms.karsiliksiz_yararlanma_form import KarsiliksizYararlanmaForm
                self.current_form = KarsiliksizYararlanmaForm(crime_data, self.calculator)
            elif crime_name == "Banka veya Kredi Kartlarının Kötüye Kullanılması":
                from forms.banka_kredi_karti_form import BankaKrediKartiForm
                self.current_form = BankaKrediKartiForm(crime_data, self.calculator)
            elif crime_name == "Görevi Yaptırmamak İçin Direnme":
                from forms.gorevi_yaptirmamak_icin_direnme_form import GoreviYaptirmamakIcinDirenmeForm
                self.current_form = GoreviYaptirmamakIcinDirenmeForm(crime_data, self.calculator)
            elif crime_name == "Suç Eşyasının Satın Alınması veya Kabul Edilmesi":
                from forms.suc_esyasi_form import SucEsyasiForm
                self.current_form = SucEsyasiForm(crime_data, self.calculator)
            elif crime_name == "Genel Güvenliğin Kasten Tehlikeye Sokulması":
                from forms.genel_guvenlik_form import GenelGuvenlikForm
                self.current_form = GenelGuvenlikForm(crime_data, self.calculator)
            elif crime_name == "Trafik Güvenliğini Tehlikeye Sokma":
                from forms.trafik_guvenligi_form import TrafikGuvenligiForm
                self.current_form = TrafikGuvenligiForm(crime_data, self.calculator)
            elif crime_name == "İmar Kirliliğine Neden Olma":
                from forms.imar_kirliligi_form import ImarKirliligiForm
                self.current_form = ImarKirliligiForm(crime_data, self.calculator)
            elif crime_name == "Uyuşturucu veya Uyarıcı Madde Ticareti Yapma":
                from forms.uyusturucu_ticareti_form import UyusturucuTicaretiForm
                self.current_form = UyusturucuTicaretiForm(crime_data, self.calculator)
            elif crime_name == "Kullanmak İçin Uyuşturucu veya Uyarıcı Madde Bulundurma/Kullanma":
                from forms.kullanmak_icin_uyusturucu_form import KullanmakIcinUyusturucuForm
                self.current_form = KullanmakIcinUyusturucuForm(crime_data, self.calculator)
            elif crime_name == "Çocukların Cinsel İstismarı":
                from forms.cocuk_cinsel_istismar_form import CocukCinselIstismarForm
                self.current_form = CocukCinselIstismarForm(crime_data, self.calculator)
            elif crime_name == "Cinsel Taciz":
                from forms.cinsel_taciz_form import CinselTacizForm
                self.current_form = CinselTacizForm(crime_data, self.calculator)
            elif crime_name == "Taksirle Öldürme":
                from forms.taksirle_oldurme_form import TaksirleOldurmeForm
                self.current_form = TaksirleOldurmeForm(crime_data, self.calculator)
            elif crime_name == "Taksirle Yaralama":
                from forms.taksirle_yaralama_form import TaksirleYaralamaForm
                self.current_form = TaksirleYaralamaForm(crime_data, self.calculator)
            elif crime_name in {
                "Resmi Belgede Sahtecilik",
                "Resmi Belgeyi Bozmak, Yok Etmek veya Gizlemek",
                "Resmi Belgenin Düzenlenmesinde Yalan Beyan",
                "Özel Belgede Sahtecilik",
                "Özel Belgeyi Bozmak, Yok Etmek veya Gizlemek",
                "Açığa İmzanın Kötüye Kullanılması",
            }:
                from forms.belgede_sahtecilik_form import BelgedeSahtecilikForm
                self.current_form = BelgedeSahtecilikForm(crime_data, self.calculator)
            elif crime_name == "Göçmen Kaçakçılığı":
                from forms.gocmen_kacakciligi_form import GocmenKacakciligiForm
                self.current_form = GocmenKacakciligiForm(crime_data, self.calculator)
            elif crime_name == "Kasten Öldürme":
                from forms.kasten_oldurme_form import KastenOldurmeForm
                self.current_form = KastenOldurmeForm(crime_data, self.calculator)
            elif crime_name == "Hükümlü veya Tutuklunun Kaçması":
                from forms.hukumlu_tutuklu_kacma_form import HukumluTutukluKacmaForm
                self.current_form = HukumluTutukluKacmaForm(crime_data, self.calculator)
            elif crime_name == "2313 sayılı Kanuna Muhalefet":
                from forms.kanun_2313_form import Kanun2313Form
                self.current_form = Kanun2313Form(crime_data, self.calculator)
            elif crime_name == "6136 sayılı Kanuna Muhalefet":
                from forms.kanun_6136_form import Kanun6136Form
                self.current_form = Kanun6136Form(crime_data, self.calculator)
            else:
                # Varsayılan genel form
                from forms.base_form import BaseCrimeForm
                self.current_form = BaseCrimeForm(crime_data, self.calculator)
            
            # Form değişikliklerini dinle
            self.current_form.form_changed.connect(self.on_current_form_changed)
            self.active_sentence_suspended = False
            self.suspended_crime_name = ""
            
            # Formu layout'a ekle
            self.form_layout.addWidget(self.current_form)
            self.form_layout.addStretch()
            
            # İlk önizlemeyi oluştur
            self.update_sentence_preview()
            
    def clear_form_layout(self):
        """Form layout'unu temizle"""
        while self.form_layout.count():
            child = self.form_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

    def _is_file_scoped_part(self, part):
        """Dosyada tek kez kurulması gereken hüküm parçalarını ayır."""
        ptype = str((part or {}).get("type", "")).strip()
        desc = str((part or {}).get("description", "")).strip()
        if ptype in {"protective", "litigation", "kanun_yollari"}:
            return True
        if ptype == "other" and desc in {
            "Cezada Mahsup",
            "Eşya Müsaderesi",
            "İhbar Bildirimi",
            "Para İadesi",
            "Kolluğa Bildirim",
        }:
            return True
        return False

    def _split_sentence_scope(self, sentence_parts):
        crime_parts = []
        file_parts = []
        for part in sentence_parts or []:
            target = file_parts if self._is_file_scoped_part(part) else crime_parts
            target.append(copy.deepcopy(part))
        return crime_parts, file_parts

    def _file_actor_scope(self, parts):
        text = " ".join(str(p.get("text", "")) for p in parts or [])
        return "child" if "adli süreçteki çocu" in text.lower() else "adult"

    def _file_scoped_record(self, parts, crime_name="", block_id=None):
        clean_parts = copy.deepcopy(parts or [])
        if not clean_parts:
            return None
        return {
            "block_id": block_id,
            "crime_name": crime_name,
            "actor_scope": self._file_actor_scope(clean_parts),
            "parts": clean_parts,
        }

    def _merge_cezada_mahsup_parts(self, grouped_parts):
        if not grouped_parts:
            return None
        actors = {actor for actor, _part in grouped_parts}
        adult_count = sum(1 for actor, _part in grouped_parts if actor == "adult")
        child_count = sum(1 for actor, _part in grouped_parts if actor == "child")
        base = copy.deepcopy(grouped_parts[0][1])
        text = str(base.get("text", ""))
        if "adult" in actors and "child" in actors:
            adult_phrase = "Sanıkların" if adult_count > 1 else "Sanığın"
            child_phrase = "adli süreçteki çocukların" if child_count > 1 else "adli süreçteki çocuğun"
            text = re.sub(
                r"^\s*(Adli süreçteki çocuğun|adli süreçteki çocuğun|Sanığın|sanığın)\s+",
                f"{adult_phrase} ve {child_phrase} ",
                text,
                count=1,
            )
        elif adult_count > 1:
            text = re.sub(
                r"^\s*(Sanığın|sanığın)\s+",
                "Sanıkların ",
                text,
                count=1,
            )
        elif child_count > 1:
            text = re.sub(
                r"^\s*(Adli süreçteki çocuğun|adli süreçteki çocuğun)\s+",
                "Adli süreçteki çocukların ",
                text,
                count=1,
            )
        base["text"] = text
        return base

    def _combine_same_description_parts(self, parts, description):
        clean_parts = [copy.deepcopy(part) for part in (parts or []) if str(part.get("text", "")).strip()]
        if not clean_parts:
            return None

        def _strip_existing_item_label(line):
            cleaned_line = str(line or "").replace("&nbsp;", " ").replace("\xa0", " ").strip()
            while True:
                unlabeled_line = re.sub(
                    r"^\s*(?:\d+\.\s*)?(?:<[^>]+>\s*)*[a-zçğıöşü]\)\s*",
                    "",
                    cleaned_line,
                    count=1,
                    flags=re.IGNORECASE,
                )
                if unlabeled_line == cleaned_line:
                    break
                cleaned_line = unlabeled_line.strip()
            return cleaned_line

        def _flatten_part_lines(source_parts):
            flattened = []
            for part in source_parts:
                text_lines = re.split(r"<br\s*/?>|\r?\n", str(part.get("text", "")).strip(), flags=re.IGNORECASE)
                for line in text_lines:
                    cleaned_line = _strip_existing_item_label(line)
                    if cleaned_line:
                        flattened.append(cleaned_line)
            return flattened

        flattened_texts = _flatten_part_lines(clean_parts)

        if len(clean_parts) == 1 and len(flattened_texts) <= 1:
            return clean_parts[0]

        if len(clean_parts) == 1 and description not in {"Eşya Müsaderesi", "İhbar Bildirimi"}:
            return clean_parts[0]

        if len(clean_parts) == 1:
            text_lines = re.split(r"<br\s*/?>|\r?\n", str(clean_parts[0].get("text", "")).strip(), flags=re.IGNORECASE)
            has_item_labels = any(re.match(r"^\s*(?:\d+\.\s*)?(?:<[^>]+>\s*)*[a-zçğıöşü]\)\s*", line.strip(), flags=re.IGNORECASE) for line in text_lines)
            if not has_item_labels:
                return clean_parts[0]

        labeled = []
        for idx, text in enumerate(flattened_texts):
            label = chr(ord("a") + idx) + ")"
            labeled.append(f"{label} {text}")

        combined = copy.deepcopy(clean_parts[0])
        combined["description"] = description
        combined["text"] = "<br>".join(labeled)
        combined["numbered"] = True
        return combined

    def _merge_multi_party_litigation_part(self, parts, description):
        """Çok sanıklı yargılama giderlerini dosya genelinde tek hüküm olarak tut."""
        clean_parts = [copy.deepcopy(part) for part in (parts or []) if str(part.get("text", "")).strip()]
        if not clean_parts:
            return None

        multi_party_parts = [
            part for part in clean_parts
            if "eşit oran" in str(part.get("text", "")).lower()
        ]
        if not multi_party_parts:
            return self._combine_same_description_parts(clean_parts, description)

        base = copy.deepcopy(multi_party_parts[0])
        texts = " ".join(str(part.get("text", "")) for part in multi_party_parts).lower()
        if "adli süreçteki çocuklardan" in texts and "sanıklardan" in texts:
            base["text"] = re.sub(
                r"(sanıklardan|adli süreçteki çocuklardan)",
                "sanıktan ve adli süreçteki çocuktan",
                str(base.get("text", "")),
                count=1,
                flags=re.IGNORECASE,
            )
        base["description"] = description
        base["numbered"] = True
        return base

    def _renumber_labeled_file_part(self, part):
        """Dosya-bazlı harfli metinlerde iç içe veya yinelenen a/b etiketlerini düzelt."""
        desc = str((part or {}).get("description", "")).strip()
        if desc not in {"Eşya Müsaderesi", "İhbar Bildirimi"}:
            return part

        text = str((part or {}).get("text", "")).strip()
        if not text:
            return part

        text_lines = re.split(r"<br\s*/?>|\r?\n", text, flags=re.IGNORECASE)
        if len(text_lines) <= 1:
            return part

        flattened_texts = []
        for line in text_lines:
            cleaned_line = str(line or "").replace("&nbsp;", " ").replace("\xa0", " ").strip()
            while True:
                unlabeled_line = re.sub(
                    r"^\s*(?:\d+\.\s*)?(?:<[^>]+>\s*)*[a-zçğıöşü]\)\s*",
                    "",
                    cleaned_line,
                    count=1,
                    flags=re.IGNORECASE,
                )
                if unlabeled_line == cleaned_line:
                    break
                cleaned_line = unlabeled_line.strip()
            if cleaned_line:
                flattened_texts.append(cleaned_line)

        if len(flattened_texts) <= 1:
            return part

        labeled = []
        for idx, text_item in enumerate(flattened_texts):
            label = chr(ord("a") + idx) + ")"
            labeled.append(f"{label} {text_item}")

        fixed = copy.deepcopy(part)
        fixed["text"] = "<br>".join(labeled)
        fixed["numbered"] = True
        return fixed

    def _combine_protective_parts(self, grouped_parts):
        groups = []
        for _record_key, parts in grouped_parts:
            clean_parts = [copy.deepcopy(part) for part in parts if str(part.get("text", "")).strip()]
            if clean_parts:
                groups.append(clean_parts)
        if not groups:
            return None

        if len(groups) == 1:
            combined = copy.deepcopy(groups[0][0])
            combined["description"] = "Koruma Tedbirleri"
            combined["text"] = "<br>".join(str(part.get("text", "")).strip() for part in groups[0])
            combined["numbered"] = True
            return combined

        labeled = []
        for idx, group in enumerate(groups):
            label = chr(ord("a") + idx) + ")"
            group_text = "<br>".join(str(part.get("text", "")).strip() for part in group)
            labeled.append(f"{label} {group_text}")

        combined = copy.deepcopy(groups[0][0])
        combined["description"] = "Koruma Tedbirleri"
        combined["text"] = "<br>".join(labeled)
        combined["numbered"] = True
        return combined

    def _merge_file_scoped_parts(self, active_file_parts=None):
        entries = []
        for record in self.fixed_file_scoped_records:
            actor = record.get("actor_scope", "adult")
            record_key = record.get("block_id")
            for part in record.get("parts", []) or []:
                entries.append((record_key, actor, copy.deepcopy(part)))

        if active_file_parts:
            actor = self._file_actor_scope(active_file_parts)
            for part in active_file_parts:
                entries.append(("active", actor, copy.deepcopy(part)))

        protective_records = []
        protective_index = {}
        mahsup_group = []
        grouped_by_desc = {}
        singleton_by_desc = {}
        for record_key, actor, part in entries:
            ptype = str(part.get("type", "")).strip()
            desc = str(part.get("description", "")).strip()
            if ptype == "protective":
                if record_key not in protective_index:
                    protective_index[record_key] = []
                    protective_records.append((record_key, protective_index[record_key]))
                protective_index[record_key].append(part)
            elif desc == "Cezada Mahsup":
                mahsup_group.append((actor, part))
            elif ptype == "kanun_yollari":
                singleton_by_desc.setdefault(desc, copy.deepcopy(part))
            else:
                grouped_by_desc.setdefault(desc, []).append(part)

        for desc in {"Kolluğa Bildirim"}:
            items = grouped_by_desc.pop(desc, [])
            if items:
                singleton_by_desc[desc] = copy.deepcopy(items[0])

        result = []
        protective_part = self._combine_protective_parts(protective_records)
        if protective_part:
            result.append(protective_part)

        mahsup_part = self._merge_cezada_mahsup_parts(mahsup_group)
        if mahsup_part:
            result.append(mahsup_part)

        ordered_descriptions = [
            "Eşya Müsaderesi",
            "İhbar Bildirimi",
            "Para İadesi",
            "Kolluğa Bildirim",
            "Vekalet Ücreti",
            "Yargılama Gideri",
            "Kanun Yolları",
        ]
        for desc in ordered_descriptions:
            if desc in singleton_by_desc:
                result.append(singleton_by_desc[desc])
                continue
            items = grouped_by_desc.pop(desc, [])
            if desc in {"Vekalet Ücreti", "Yargılama Gideri"}:
                combined = self._merge_multi_party_litigation_part(items, desc)
            else:
                combined = self._combine_same_description_parts(items, desc)
            if combined:
                result.append(self._renumber_labeled_file_part(combined))

        for desc, items in grouped_by_desc.items():
            combined = self._combine_same_description_parts(items, desc)
            if combined:
                result.append(self._renumber_labeled_file_part(combined))
        return result

    def _make_judgment_block_part(self, parts, crime_name=""):
        lines = []
        preview_lines = []
        for part in parts or []:
            text = str(part.get("text", "")).strip()
            if not text:
                continue
            lines.append(self._apply_crime_name_bold_for_part(text, part))
            desc = str(part.get("description", "")).strip()
            preview_text = self._apply_crime_name_bold_for_part(text, part)
            if desc:
                preview_text = f'<span style="color:#2563eb; font-weight:700;">{desc}</span><br>{preview_text}'
            preview_lines.append(preview_text)
        if not lines:
            return None
        desc = f"Sabit Hüküm - {crime_name}" if crime_name else "Sabit Hüküm"
        return {
            "type": "judgment_block",
            "text": "<br>".join(lines),
            "preview_text": "<br>".join(preview_lines),
            "description": desc,
            "numbered": True,
        }

    def _current_sentence_parts(self):
        return self.sentence_list.get_all_parts() if hasattr(self, "sentence_list") else []

    def _combined_sentence_parts(self):
        combined = []
        for block in self.fixed_judgment_blocks:
            block_part = self._make_judgment_block_part(
                block.get("parts", []),
                block.get("crime_name", ""),
            )
            if block_part:
                combined.append(block_part)

        active_parts = self._current_sentence_parts()
        active_crime_parts, active_file_parts = self._split_sentence_scope(active_parts)
        if not active_parts and not self.fixed_judgment_blocks:
            self.last_file_scoped_parts = []

        if active_crime_parts and not self.active_sentence_suspended:
            active_block = self._make_judgment_block_part(active_crime_parts, self.crime_combo.currentText())
            if active_block:
                combined.append(active_block)

        self.last_file_scoped_parts = self._merge_file_scoped_parts(
            active_file_parts if active_parts else None,
        )
        combined.extend(copy.deepcopy(self.last_file_scoped_parts))
        return combined

    def _current_has_fixable_crime_parts(self):
        crime_parts, _file_parts = self._split_sentence_scope(self._current_sentence_parts())
        return bool(crime_parts and not self.active_sentence_suspended)

    def _update_fixed_judgment_label(self):
        count = len(self.fixed_judgment_blocks)
        if count:
            self.fixed_judgment_label.setText(f"Sabitlenen hüküm: {count}")
            self.fixed_judgment_label.setVisible(True)
            if self._current_has_fixable_crime_parts():
                self.fix_judgment_btn.setText("Hükmü Sabitle")
                self.fix_judgment_btn.setToolTip("Aktif hükmü dosyaya sabitler; yeni suç seçildiğinde önceki hüküm korunur.")
            else:
                self.fix_judgment_btn.setText("Son Sabiti Sil")
                self.fix_judgment_btn.setToolTip("En son sabitlenen hüküm bloğunu kaldırır.")
        else:
            self.fixed_judgment_label.setText("Sabitlenen hüküm yok.")
            self.fixed_judgment_label.setVisible(False)
            self.fix_judgment_btn.setText("Hükmü Sabitle")
            self.fix_judgment_btn.setToolTip("Aktif hükmü dosyaya sabitler; yeni suç seçildiğinde önceki hüküm korunur.")

    def toggle_fixed_judgment(self):
        if self._current_has_fixable_crime_parts():
            self.fix_current_judgment()
        elif self.fixed_judgment_blocks:
            self.remove_last_fixed_judgment()
        else:
            self.fix_current_judgment()

    def on_current_form_changed(self):
        if self.active_sentence_suspended:
            self.active_sentence_suspended = False
            self.suspended_crime_name = ""
        self.update_sentence_preview()

    def fix_current_judgment(self):
        """Aktif suç hükmünü dosya hükmüne sabitle."""
        sentence_parts = self._current_sentence_parts()
        crime_parts, file_parts = self._split_sentence_scope(sentence_parts)
        if not crime_parts:
            QMessageBox.warning(self, "Uyarı", "Sabitlenecek suç hükmü bulunmuyor.")
            return

        current_crime_name = self.crime_combo.currentText()
        block_id = self._fixed_judgment_next_id
        self._fixed_judgment_next_id += 1
        self.fixed_judgment_blocks.append({
            "id": block_id,
            "crime_name": current_crime_name,
            "parts": copy.deepcopy(crime_parts),
            "form_data": copy.deepcopy(self.current_form.get_form_data()) if hasattr(self, "current_form") else {},
        })
        file_record = self._file_scoped_record(file_parts, current_crime_name, block_id)
        if file_record:
            self.fixed_file_scoped_records.append(file_record)
        self.last_file_scoped_parts = self._merge_file_scoped_parts()

        self.load_crime_form(current_crime_name)
        self.active_sentence_suspended = True
        self.suspended_crime_name = current_crime_name
        self.sentence_list.clear()
        self._update_fixed_judgment_label()
        self.sentence_preview.setHtml(self.generate_preview_text(self._combined_sentence_parts()))

    def remove_last_fixed_judgment(self):
        """En son sabitlenen hüküm bloğunu kaldır."""
        if not self.fixed_judgment_blocks:
            return
        removed = self.fixed_judgment_blocks.pop()
        removed_id = removed.get("id")
        self.fixed_file_scoped_records = [
            record for record in self.fixed_file_scoped_records
            if record.get("block_id") != removed_id
        ]
        removed_crime_name = removed.get("crime_name", "")
        removed_form_data = copy.deepcopy(removed.get("form_data") or {})

        if removed_crime_name and removed_form_data:
            if self.crime_combo.currentText() == removed_crime_name:
                self.load_crime_form(removed_crime_name)
            else:
                self.crime_combo.setCurrentText(removed_crime_name)
            if hasattr(self, "current_form") and hasattr(self.current_form, "restore_form_data"):
                self.current_form.restore_form_data(removed_form_data)
            self.active_sentence_suspended = False
            self.suspended_crime_name = ""
        elif self.crime_combo.currentText() == removed_crime_name:
            self.active_sentence_suspended = True
            self.suspended_crime_name = removed_crime_name
            self.sentence_list.clear()
        else:
            self.active_sentence_suspended = False
            self.suspended_crime_name = ""
        self._update_fixed_judgment_label()
        self.last_file_scoped_parts = self._merge_file_scoped_parts()
        if removed_crime_name and removed_form_data:
            self.update_sentence_preview()
        self.sentence_preview.setHtml(self.generate_preview_text(self._combined_sentence_parts()))
                
    def update_sentence_preview(self):
        """Hüküm metni önizlemesini güncelle"""
        if hasattr(self, 'current_form'):
            try:
                # Form verilerini al
                form_data = self.current_form.get_form_data()
                
                # Ceza hesapla
                penalty_result = self.current_form.calculate_penalty()
                
                # Hüküm parçalarını oluştur
                sentence_parts = self.current_form.generate_sentence_parts(form_data, penalty_result)
                if hasattr(self.current_form, "normalize_common_provision_part_order"):
                    sentence_parts = self.current_form.normalize_common_provision_part_order(sentence_parts)
                
                # Sürüklenebilir listeyi güncelle
                self.sentence_list.clear()
                for part in sentence_parts:
                    self.sentence_list.add_sentence_part(part)
                
                # Önizleme metnini oluştur
                # Önizleme ile final aynı numaralandırma/veri kaynağını kullansın
                preview_source = (
                    self._combined_sentence_parts()
                    if self.fixed_judgment_blocks or self.active_sentence_suspended
                    else self.sentence_list.get_all_parts()
                )
                preview_text = self.generate_preview_text(preview_source)
                self.sentence_preview.setHtml(preview_text)
                self._update_fixed_judgment_label()
                # Her güncellemede en alta kaydır
                try:
                    self.sentence_list.scrollToBottom()
                    self.sentence_preview.verticalScrollBar().setValue(
                        self.sentence_preview.verticalScrollBar().maximum()
                    )
                except Exception:
                    pass
                
            except Exception as e:
                print(f"Hata: {e}")
                self.sentence_preview.setPlainText(f"Hata oluştu: {str(e)}")
            
    def generate_preview_text(self, sentence_parts):
        """Önizleme metni oluştur"""
        import re

        def _normalize_breaks(text):
            if not text:
                return ""
            t = str(text)
            t = (
                t.replace("adli", "adli").replace("Adli", "Adli")
                 .replace("ADLI", "ADLI")
                 .replace("adlİ", "adli").replace("Adlİ", "Adli")
                 .replace("a", "a").replace("A", "A")
                 .replace("i", "i").replace("I", "I")
                 .replace("u", "u").replace("U", "U")
                 .replace("e", "e").replace("E", "E")
            )
            t = re.sub(r"<br\s*/?>", "<br>", t, flags=re.IGNORECASE)
            t = re.sub(r"(\s*<br>\s*){2,}", "<br>", t, flags=re.IGNORECASE)
            t = re.sub(r"^(\s*<br>\s*)+", "", t, flags=re.IGNORECASE)
            t = re.sub(r"(\s*<br>\s*)+$", "", t, flags=re.IGNORECASE)
            return t.strip()

        def _with_preview_heading(part):
            text = _normalize_breaks(part.get("text", ""))
            text = self._apply_crime_name_bold_for_part(text, part)
            if not text:
                return ""
            desc = str(part.get("description", "")).strip()
            if not desc:
                return text
            return f'<span style="color:#2563eb; font-weight:700;">{desc}</span><br>{text}'

        # Preview'da başlıklar parça bazında görünür;
        # numaralandırma kuralı final ile aynı kalır.
        split_out_types = {"other", "protective", "litigation", "kanun_yollari"}
        judgment_block_parts = [p for p in sentence_parts if p.get("type") == "judgment_block"]
        core_parts = [
            p for p in sentence_parts
            if p.get("type") not in split_out_types and p.get("type") != "judgment_block"
        ]
        other_parts = [p for p in sentence_parts if p.get("type") in split_out_types]

        render_parts = []
        if judgment_block_parts:
            for p in judgment_block_parts:
                text = _normalize_breaks(p.get("preview_text") or p.get("text", ""))
                if text:
                    render_parts.append({"text": text, "numbered": p.get("numbered", True)})
        elif core_parts:
            core_lines = [_with_preview_heading(p) for p in core_parts]
            core_lines = [line for line in core_lines if line]
            if core_lines:
                render_parts.append({"text": "<br>".join(core_lines), "numbered": True})
        # Kanun yolları her zaman en altta gösterilir.
        other_parts.sort(key=lambda p: 1 if p.get("type") == "kanun_yollari" else 0)
        for p in other_parts:
            txt = _with_preview_heading(p)
            if not txt:
                continue
            render_parts.append({"text": txt, "numbered": p.get("numbered", True)})

        html = '<div style="font-family: Arial, sans-serif; line-height: 1.35;">'
        counter = 1
        for part in render_parts:
            part_text = part["text"]
            heading_html = ""
            body_text = part_text

            # Eğer parça mavi başlıkla başlıyorsa başlığı numaranın üstüne taşı
            m = re.match(r'^\s*(<span style="color:#2563eb; font-weight:700;">.*?</span>)<br>(.*)$', part_text, flags=re.DOTALL)
            if m:
                heading_html = m.group(1)
                body_text = m.group(2)

            if heading_html:
                html += f'<p style="margin:0; padding:0;">{heading_html}</p>'

            if part.get("numbered", True):
                html += f'<p style="margin:0; padding:0;"><strong>{counter}.</strong> {body_text}</p>'
                counter += 1
            else:
                html += f'<p style="margin:0; padding:0;">{body_text}</p>'
        
        html += '</div>'
        return html

    def _crime_name_phrases(self):
        """Metinde vurgulanacak suç adı ifadeleri."""
        return sorted(
            [name.strip().lower() for name in suc_tanimlari.keys() if isinstance(name, str) and name.strip()],
            key=len,
            reverse=True,
        )

    def _bold_crime_names(self, text):
        """Suç adı ifadelerini HTML içinde (tag dışı bölgelerde) kalınlaştır."""
        import re

        if not text:
            return text

        phrases = self._crime_name_phrases()
        if not phrases:
            return text

        # HTML tag dışı düz metin parçalarında çalış.
        chunks = re.split(r"(<[^>]+>)", str(text))
        for i, chunk in enumerate(chunks):
            if i % 2 == 1:  # tag
                continue
            updated = chunk
            for phrase in phrases:
                patt = re.compile(rf"(?<!\w)({re.escape(phrase)})(?!\w)", re.IGNORECASE)
                updated = patt.sub(lambda m: f"<b>{m.group(1)}</b>", updated)
            chunks[i] = updated
        return "".join(chunks)

    def _apply_crime_name_bold_for_part(self, text, part):
        """Suç adı vurgusunu yalnız temel suç cümlesinde uygula."""
        ptype = str((part or {}).get("type", "")).strip().lower()
        if ptype == "base_crime":
            return self._bold_crime_names(text)
        return text
        
    def recalculate_sentence(self):
        """Sıralama değiştiğinde hükmü yeniden hesapla"""
        if hasattr(self, 'current_form'):
            # Yeni sıralamaya göre önizlemeyi güncelle
            sentence_parts = (
                self._combined_sentence_parts()
                if self.fixed_judgment_blocks or self.active_sentence_suspended
                else self.sentence_list.get_all_parts()
            )
            preview_text = self.generate_preview_text(sentence_parts)
            self.sentence_preview.setHtml(preview_text)
            
    def generate_final_sentence(self):
        """Final hüküm metnini oluştur"""
        sentence_parts = (
            self._combined_sentence_parts()
            if self.fixed_judgment_blocks or self.active_sentence_suspended
            else self.sentence_list.get_all_parts()
        )
        
        if not sentence_parts:
            QMessageBox.warning(self, "Uyarı", "Henüz hüküm metni oluşturulmamış!")
            return
            
        # Yeni pencerede göster
        dialog = QDialog(self)
        dialog.setWindowTitle("Final Hüküm Metni")
        dialog.resize(800, 600)
        
        layout = QVBoxLayout(dialog)
        
        # Metin alanı
        text_edit = QTextEdit()
        text_edit.setReadOnly(False)  # Düzenlenebilir
        
        final_text = self.generate_final_text(sentence_parts)
        text_edit.setHtml(final_text)
        
        layout.addWidget(text_edit)
        
        # Butonlar
        button_layout = QHBoxLayout()

        udf_btn = QPushButton("UDF Kopyala")
        udf_btn.setStyleSheet("""
            QPushButton {
                background-color: #e53e3e;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c53030;
            }
            QPushButton:pressed {
                background-color: #9b2c2c;
            }
        """)
        udf_btn.clicked.connect(lambda: self.copy_udf(text_edit))

        word_copy_btn = QPushButton("Word Kopyala")
        word_copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #185abd;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #174ea6;
            }
            QPushButton:pressed {
                background-color: #123d82;
            }
        """)
        word_copy_btn.clicked.connect(lambda: self.copy_rich_text(text_edit))

        save_btn = QPushButton("Kaydet")
        save_btn.clicked.connect(lambda: self.save_sentence(text_edit.toPlainText()))
        
        close_btn = QPushButton("Kapat")
        close_btn.clicked.connect(dialog.close)
        
        button_layout.addSpacing(28)
        button_layout.addWidget(udf_btn)
        button_layout.addWidget(word_copy_btn)
        button_layout.addWidget(save_btn)
        button_layout.addStretch()
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        dialog.exec()

    def copy_rich_text(self, text_edit):
        """Metni Word'e uygun zengin metin olarak panoya kopyala."""
        try:
            mime = QMimeData()
            mime.setHtml(text_edit.toHtml())
            mime.setText(text_edit.toPlainText())
            QApplication.clipboard().setMimeData(mime)
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Kopyalama hatası: {str(e)}")

    def copy_udf(self, text_edit):
        """Final metni UDF olarak temp klasöre çıkar."""
        try:
            html_content = text_edit.toHtml()
            udf_path = export_html_to_temp_udf(html_content, base_name="hukum", tabify=True)

            try:
                os.startfile(udf_path)
            except Exception:
                pass
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"UDF oluşturma hatası: {str(e)}")
        
    def generate_final_text(self, sentence_parts):
        """Final metin formatı"""
        import re
        render_parts = self._prepare_render_parts(sentence_parts)

        def _is_all_caps_line(plain: str) -> bool:
            letters = [ch for ch in plain if ch.isalpha()]
            if not letters:
                return False
            return all(ch == ch.upper() for ch in letters)

        def _format_template_text(text: str) -> str:
            # UDF benzeri görünüm için tabları görünür boşluğa çevir
            text = text.replace("\t", "&emsp;")

            # Satır bazında ALL-CAPS bold (TCK* hariç)
            parts = text.split("<br>")
            out_parts = []
            for line in parts:
                if "<b>" in line:
                    out_parts.append(line)
                    continue
                plain = re.sub(r"<[^>]+>", "", line).strip()
                if plain.startswith("TCK"):
                    out_parts.append(line)
                    continue
                if _is_all_caps_line(plain):
                    out_parts.append(f"<b>{line}</b>")
                else:
                    out_parts.append(line)
            return "<br>".join(out_parts)

        html = '''
        <div style="font-family: 'Times New Roman', serif; font-size: 12pt; line-height: 1.8;">
        '''
        
        counter = 1
        for part in render_parts:
            rendered_text = self._apply_crime_name_bold_for_part(part["text"], part)
            if part.get("numbered", True):
                html += f'<p style="text-align: justify; margin-bottom: 16px;">{counter}. {_format_template_text(rendered_text)}</p>'
                counter += 1
            else:
                html += f'<p style="text-align: justify; margin-bottom: 16px;">{_format_template_text(rendered_text)}</p>'
        
        html += '</div>'
        return html

    def _prepare_render_parts(self, sentence_parts):
        """Numaralandırma kurallarına göre çıktı parçalarını hazırla."""
        import re

        def _normalize_breaks(text):
            if not text:
                return ""
            t = str(text)
            t = (
                t.replace("adli", "adli").replace("Adli", "Adli")
                 .replace("ADLI", "ADLI")
                 .replace("adlİ", "adli").replace("Adlİ", "Adli")
                 .replace("a", "a").replace("A", "A")
                 .replace("i", "i").replace("I", "I")
                 .replace("u", "u").replace("U", "U")
                 .replace("e", "e").replace("E", "E")
            )
            t = re.sub(r"<br\s*/?>", "<br>", t, flags=re.IGNORECASE)
            t = re.sub(r"(\s*<br>\s*){2,}", "<br>", t, flags=re.IGNORECASE)
            t = re.sub(r"^(\s*<br>\s*)+", "", t, flags=re.IGNORECASE)
            t = re.sub(r"(\s*<br>\s*)+$", "", t, flags=re.IGNORECASE)
            return t.strip()

        split_out_types = {"other", "protective", "litigation", "kanun_yollari"}
        judgment_block_parts = [p for p in sentence_parts if p.get("type") == "judgment_block"]
        core_parts = [
            p for p in sentence_parts
            if p.get("type") not in split_out_types and p.get("type") != "judgment_block"
        ]
        other_parts = [p for p in sentence_parts if p.get("type") in split_out_types]

        prepared = []

        if judgment_block_parts:
            for p in judgment_block_parts:
                text = _normalize_breaks(p.get("text", ""))
                if text:
                    prepared.append({
                        "text": text,
                        "numbered": p.get("numbered", True),
                    })
        elif core_parts:
            core_lines = [
                _normalize_breaks(self._apply_crime_name_bold_for_part(p.get("text", ""), p))
                for p in core_parts
                if p.get("text")
            ]
            core_lines = [line for line in core_lines if line]
            if core_lines:
                prepared.append({
                    "text": "<br>".join(core_lines),
                    "numbered": True,
                })

        # Kanun yolları her zaman en altta gösterilir.
        other_parts.sort(key=lambda p: 1 if p.get("type") == "kanun_yollari" else 0)
        for p in other_parts:
            prepared.append({
                "text": _normalize_breaks(p.get("text", "")),
                "numbered": p.get("numbered", True),
            })

        return prepared
        
    def save_sentence(self, text):
        """Hükümü dosyaya kaydet"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Hükmü Kaydet", "", "Metin Dosyası (*.txt);;Word Dosyası (*.docx)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(text)
                QMessageBox.information(self, "Başarılı", "Hüküm başarıyla kaydedildi!")
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Kaydetme hatası: {str(e)}")

    def clear_all(self):
        """Tüm alanları temizle"""
        reply = ask_yes_no(self, "Onay", "Tüm veriler silinecek. Emin misiniz?")
        
        if reply == QMessageBox.Yes:
            if hasattr(self, 'current_form'):
                self.current_form.clear_form()
            self.sentence_list.clear()
            self.sentence_preview.clear()
            self.penalty_history.clear()
            self.fixed_judgment_blocks.clear()
            self.fixed_file_scoped_records.clear()
            self._fixed_judgment_next_id = 1
            self.last_file_scoped_parts.clear()
            self.active_sentence_suspended = False
            self._update_fixed_judgment_label()
            
    def get_modern_style(self):
        """Modern Qt stil şeması - Uyarıları düzeltilmiş"""
        style = """
        QMainWindow {
            background-color: #f5f7fa;
        }

        QMenuBar {
            background: #ffffff;
            border-bottom: 1px solid #e2e8f0;
            padding: 3px 6px;
            color: #334155;
            font-size: 13px;
            font-weight: 600;
        }

        QMenuBar::item {
            background: transparent;
            padding: 6px 10px;
            border-radius: 6px;
            margin: 0 2px;
        }

        QMenuBar::item:selected {
            background: #eef6ff;
            color: #1e3a8a;
        }

        QMenu {
            background: #ffffff;
            border: 1px solid #dbe3ee;
            border-radius: 8px;
            padding: 6px;
        }

        QMenu::item {
            padding: 8px 24px 8px 10px;
            border-radius: 6px;
            color: #334155;
            font-size: 13px;
        }

        QMenu::item:selected {
            background: #eef6ff;
            color: #1e3a8a;
        }
        
        #leftPanel, #rightPanel {
            background-color: white;
            border-radius: 12px;
            border: 1px solid #e2e8f0;
        }
        
        #mainTitle {
            font-size: 18px;
            font-weight: bold;
            color: #2d3748;
            padding: 16px 0;
            border-bottom: 2px solid #2E86AB;
        }
        
        #sectionTitle {
            font-size: 18px;
            font-weight: bold;
            color: #2d3748;
            padding: 8px 0;
        }
        
        QGroupBox {
            font-size: 14px;
            font-weight: bold;
            color: #4a5568;
            border: 2px solid #e2e8f0;
            border-radius: 8px;
            margin-top: 16px;
            padding-top: 8px;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 8px 0 8px;
            background-color: white;
        }

        QGroupBox[emphasizedSection="true"]::title {
            color: #334155;
            font-weight: 700;
        }
        
        #mainGroup {
            border-color: #e2e8f0;
        }
        
        QComboBox {
            border: 2px solid #e2e8f0;
            border-radius: 8px;
            padding: 10px 30px 10px 12px;
            background-color: white;
            color: #2d3748;
            font-size: 14px;
            font-weight: 500;
            min-height: 20px;
            selection-background-color: #2E86AB;
        }

        QComboBox:hover {
            border-color: #a0afc0;
            background-color: #f7fafc;
        }

        QComboBox:focus {
            border-color: #2E86AB;
            background-color: white;
            outline: none;
        }

        QComboBox:on {
            border-color: #2E86AB;
            background-color: white;
        }

        QComboBox QAbstractItemView {
            background-color: white;
            color: #2d3748;
            border: 2px solid #2E86AB;
            border-radius: 8px;
            font-size: 14px;
            selection-background-color: #2E86AB;
            selection-color: white;
            outline: none;
            padding: 4px;
            margin: 2px;
        }

        QComboBox QAbstractItemView::item {
            height: 32px;
            padding: 8px 12px;
            border: none;
            border-radius: 4px;
            margin: 1px 2px;
        }

        QComboBox QAbstractItemView::item:hover {
            background-color: #f0f8ff;
            color: #1a365d;
        }

        QComboBox QAbstractItemView::item:selected {
            background-color: #2E86AB;
            color: white;
            font-weight: 600;
        }

        QComboBox QAbstractItemView::item:selected:hover {
            background-color: #24749C;
            color: white;
        }

        QComboBox#modernCombo {
            color: #1e293b;
            font-weight: 800;
            font-size: 14px;
            padding-top: 9px;
            padding-bottom: 9px;
        }

        QComboBox#modernCombo QAbstractItemView {
            color: #1f2937;
            font-size: 13px;
            padding: 1px;
        }

        QComboBox#modernCombo QAbstractItemView::item {
            height: 22px;
            padding: 2px 8px;
            color: #1f2937;
            font-weight: 600;
        }

        QComboBox#articleCombo {
            color: #1e293b;
            font-weight: 800;
            font-size: 14px;
            padding-top: 9px;
            padding-bottom: 9px;
        }

        QComboBox#articleCombo QAbstractItemView {
            color: #1f2937;
            font-size: 13px;
            padding: 2px;
        }

        QComboBox#articleCombo QAbstractItemView::item {
            height: 24px;
            padding: 3px 8px;
            color: #1f2937;
            font-weight: 600;
        }

        QScrollBar:vertical {
            background: #E6E6E6;
            width: 20px;
            margin: 14px 2px 14px 2px;
            border-radius: 9px;
        }

        QScrollBar::handle:vertical {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                        stop:0 rgba(255, 255, 255, 1.0),
                                        stop:1 rgba(241, 245, 249, 1.0));
            border: 1px solid rgba(148, 163, 184, 0.85);
            min-height: 56px;
            border-radius: 9px;
        }

        QScrollBar::handle:vertical:hover {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                        stop:0 rgba(255, 255, 255, 1.0),
                                        stop:1 rgba(248, 250, 252, 1.0));
        }

        QScrollBar::handle:vertical:pressed {
            background: rgba(226, 232, 240, 1.0);
        }

        QScrollBar::sub-line:vertical {
            subcontrol-origin: margin;
            subcontrol-position: top;
            height: 14px;
            background: transparent;
            border: none;
            border-radius: 0px;
        }

        QScrollBar::up-arrow:vertical {
            image: url("__SCROLL_ICON_UP__");
            width: 8px;
            height: 8px;
            background: transparent;
        }

        QScrollBar::add-line:vertical {
            subcontrol-origin: margin;
            subcontrol-position: bottom;
            height: 14px;
            background: transparent;
            border: none;
            border-radius: 0px;
        }

        QScrollBar::down-arrow:vertical {
            image: url("__SCROLL_ICON_DOWN__");
            width: 8px;
            height: 8px;
            background: transparent;
        }

        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {
            background: #E6E6E6;
        }

        QScrollBar:horizontal {
            background: #E6E6E6;
            height: 20px;
            margin: 2px 14px 2px 14px;
            border-radius: 9px;
        }

        QScrollBar::handle:horizontal {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                        stop:0 rgba(255, 255, 255, 1.0),
                                        stop:1 rgba(241, 245, 249, 1.0));
            border: 1px solid rgba(148, 163, 184, 0.85);
            min-width: 56px;
            border-radius: 9px;
        }

        QScrollBar::handle:horizontal:hover {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                        stop:0 rgba(255, 255, 255, 1.0),
                                        stop:1 rgba(248, 250, 252, 1.0));
        }

        QScrollBar::handle:horizontal:pressed {
            background: rgba(226, 232, 240, 1.0);
        }

        QScrollBar::sub-line:horizontal {
            subcontrol-origin: margin;
            subcontrol-position: left;
            width: 14px;
            background: transparent;
            border: none;
            border-radius: 0px;
        }

        QScrollBar::left-arrow:horizontal {
            image: url("__SCROLL_ICON_LEFT__");
            width: 8px;
            height: 8px;
            background: transparent;
        }

        QScrollBar::add-line:horizontal {
            subcontrol-origin: margin;
            subcontrol-position: right;
            width: 14px;
            background: transparent;
            border: none;
            border-radius: 0px;
        }

        QScrollBar::right-arrow:horizontal {
            image: url("__SCROLL_ICON_RIGHT__");
            width: 8px;
            height: 8px;
            background: transparent;
        }

        QScrollBar::add-page:horizontal,
        QScrollBar::sub-page:horizontal {
            background: #E6E6E6;
        }
        
        #formScrollArea {
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            background-color: #fafafa;
        }
        
        #sentenceList {
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            background-color: #fafafa;
            min-height: 200px;
        }
        
        #sentencePreview {
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            background-color: white;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 13px;
            line-height: 1.6;
        }
        
        #primaryButton {
            background-color: #2E86AB;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 12px 24px;
            font-size: 14px;
            font-weight: bold;
            min-width: 120px;
        }
        
        #primaryButton:hover {
            background-color: #24749C;
        }
        
        #primaryButton:pressed {
            background-color: #1D5F7F;
        }
        
        #secondaryButton {
            background-color: #A23B72;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 12px 24px;
            font-size: 14px;
            font-weight: bold;
            min-width: 120px;
        }
        
        #secondaryButton:hover {
            background-color: #8A3160;
        }
        
        #dangerButton {
            background-color: #e53e3e;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 12px 24px;
            font-size: 14px;
            font-weight: bold;
            min-width: 120px;
        }
        
        #dangerButton:hover {
            background-color: #c53030;
        }
        
        QCheckBox {
            font-size: 13px;
            color: #4a5568;
            padding: 4px 0;
        }

        QRadioButton {
            font-size: 13px;
            color: #4a5568;
            padding: 4px 0;
        }

        QRadioButton::indicator {
            width: 16px;
            height: 16px;
        }

        QRadioButton#crimeDateOption {
            font-size: 13px;
            color: #1f2937;
            font-weight: 600;
            padding: 1px 0;
        }

        QRadioButton#crimeDateOption::indicator {
            width: 14px;
            height: 14px;
        }

        QGroupBox#crimeDateGroup {
            margin-top: 12px;
            padding-top: 6px;
        }
        
        QCheckBox::indicator {
            width: 18px;
            height: 18px;
            border-radius: 3px;
            border: 2px solid #e2e8f0;
            background-color: white;
        }
        
        QCheckBox::indicator:checked {
            background-color: #2E86AB;
            border-color: #2E86AB;
        }
        
        QLineEdit {
            padding: 8px 12px;
            border: 2px solid #e2e8f0;
            border-radius: 6px;
            font-size: 13px;
            background-color: white;
        }
        
        QLineEdit:focus {
            border-color: #2E86AB;
        }
        
        QLabel {
            color: #4a5568;
            font-size: 13px;
        }
        """
        return (
            style
            .replace("__SCROLL_ICON_UP__", SCROLL_ICON_UP)
            .replace("__SCROLL_ICON_DOWN__", SCROLL_ICON_DOWN)
            .replace("__SCROLL_ICON_LEFT__", SCROLL_ICON_LEFT)
            .replace("__SCROLL_ICON_RIGHT__", SCROLL_ICON_RIGHT)
        )

def main():
    try:
        cleanup_udf_temp_dir()
    except Exception:
        pass
    create_desktop_shortcut_if_needed()
    try:
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_Use96Dpi, True)
    except Exception:
        pass
    try:
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.RoundPreferFloor
        )
    except Exception:
        pass
    app = QApplication(sys.argv)
    available_styles = {style.lower(): style for style in QStyleFactory.keys()}
    preferred_style = (
        available_styles.get("windowsvista")
        or available_styles.get("windows11")
        or available_styles.get("windows")
        or available_styles.get("fusion")
    )
    if preferred_style:
        app.setStyle(preferred_style)
    app.setFont(QFont("Segoe UI", 8))
    
    # Uygulama ikonu (logo.ico varsa kullan)
    runtime_icon_path = resolve_runtime_path(APP_ICON_PATH)
    if runtime_icon_path.exists():
        app_icon = QIcon(str(runtime_icon_path))
        app.setWindowIcon(app_icon)
    else:
        app_icon = QIcon()
    
    window = MainWindow()
    if not app_icon.isNull():
        window.setWindowIcon(app_icon)
    window.show()
    
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
