# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

import PySide6
import shiboken6
from PySide6.QtCore import qVersion

expected_qt_version = "6.11.0"
component_versions = {
    "Qt": qVersion(),
    "PySide6": PySide6.__version__,
    "Shiboken6": shiboken6.__version__,
}
if any(version != expected_qt_version for version in component_versions.values()):
    versions = ", ".join(f"{name}: {version}" for name, version in component_versions.items())
    raise SystemExit(
        f"Derleme için Qt, PySide6 ve Shiboken6 {expected_qt_version} gereklidir. "
        f"Bulunan sürümler: {versions}. Aynı Python ortamında requirements.txt dosyasını kurun."
    )

project_dir = Path(SPECPATH)

datas = []

for folder_name in ("assets", "templates", "data", "LICENSES"):
    folder_path = project_dir / folder_name
    if folder_path.exists():
        datas.append((str(folder_path), folder_name))

for file_name in ("THIRD_PARTY.md", "README.md", "RELEASE_NOTES.txt"):
    file_path = project_dir / file_name
    if file_path.exists():
        datas.append((str(file_path), "."))

hiddenimports = [
    "shiboken6",
    "PySide6.QtCore",
    "PySide6.QtGui",
    "PySide6.QtWidgets",
]

for package_name in ("forms", "widgets", "utils", "data"):
    package_dir = project_dir / package_name
    if not package_dir.exists():
        continue
    hiddenimports += [
        f"{package_name}.{path.stem}"
        for path in sorted(package_dir.glob("*.py"))
        if path.stem != "__init__"
    ]

hiddenimports = sorted(set(hiddenimports))


a = Analysis(
    ["main.py"],
    pathex=[str(project_dir)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["PySide6.QtVirtualKeyboard"],
    noarchive=False,
    optimize=0,
)

# QtGui's PyInstaller hook collects every platform input-context plugin.
# CezaKurMatik does not use Qt Virtual Keyboard, which is GPL-only in the
# open-source Qt distribution, so keep that optional plugin out of the bundle.
def _is_virtual_keyboard_entry(entry):
    return any("virtualkeyboard" in str(part).replace("\\", "/").lower() for part in entry)


a.binaries = [entry for entry in a.binaries if not _is_virtual_keyboard_entry(entry)]
a.datas = [entry for entry in a.datas if not _is_virtual_keyboard_entry(entry)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    exclude_binaries=False,
    name="CezaKurMatik",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(project_dir / "assets" / "logo.ico") if (project_dir / "assets" / "logo.ico").exists() else None,
)
