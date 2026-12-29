# -*- mode: python ; coding: utf-8 -*-
import os

a = Analysis(
    ["src/logo2pdf/__main__.py"],
    pathex=["src"],
    binaries=[],
    datas=[("files", "files"), ("pyproject.toml", ".")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="logo2pdf",
    icon=os.path.join("files", "images", "icon.ico"),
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
)

a.binaries = a.binaries - TOC(
    [
        ("tcl85.dll", None, None),
        ("tk85.dll", None, None),
        ("_tkinter", None, None),
    ]
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="logo2pdf",
)
