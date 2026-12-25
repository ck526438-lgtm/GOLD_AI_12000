# -*- mode: python ; coding: utf-8 -*-
# Spec PyInstaller — GOLD AI 12,000 AGENTS (Windows, --onedir)
# Construire l'icône avant : scripts/make_icon.ps1 (fait par build_windows.bat et la CI).

from pathlib import Path

project_root = Path(SPECPATH)
icon_file = project_root / "assets" / "icon.ico"
version_file = project_root / "version_info.txt"

analysis = Analysis(
    ["desktop_app.py"],
    pathex=[str(project_root)],
    binaries=[],
    datas=[("config/settings.json", "config")],
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=["pytest"],
    noarchive=False,
)

if icon_file.exists():
    analysis.datas.append((str(icon_file), "assets"))

pyz = PYZ(analysis.pure)

exe = EXE(
    pyz,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="GOLD_AI_12000",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    icon=str(icon_file) if icon_file.exists() else None,
    version=str(version_file) if version_file.exists() else None,
)

collection = COLLECT(
    exe,
    analysis.binaries,
    analysis.datas,
    strip=False,
    upx=False,
    name="GOLD_AI_12000",
)
