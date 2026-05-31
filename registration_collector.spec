# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Registration Collector (macOS GUI)."""

from pathlib import Path

block_cipher = None
root = Path(SPECPATH)
src = root / "src"
icons = root / "resources" / "icons"

datas = []
if icons.is_dir() and any(icons.iterdir()):
    datas.append((str(icons), "resources/icons"))

a = Analysis(
    [str(src / "registration_collector" / "__main__.py")],
    pathex=[str(src)],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="registration-collector",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
