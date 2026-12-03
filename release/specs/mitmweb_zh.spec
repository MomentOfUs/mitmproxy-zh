# -*- mode: python ; coding: utf-8 -*-
"""Standalone one-file build of the localized mitmweb UI.

Build from the repository root with:
    .venv\\Scripts\\pyinstaller.exe --noconfirm --clean release/specs/mitmweb_zh.spec

The result is written to ``dist/mitmweb-zh.exe``.
"""

from pathlib import Path

root = Path(SPECPATH).parent.parent  # repository root

a = Analysis(
    [str(root / "release" / "specs" / "mitmweb_zh_entry.py")],
    pathex=[str(root)],
    binaries=[],
    datas=[],
    hiddenimports=["mitmproxy.script"],
    hookspath=[str(root / "mitmproxy" / "utils" / "pyinstaller")],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="mitmweb-zh",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    icon=str(root / "release" / "specs" / "icon.ico"),
)
