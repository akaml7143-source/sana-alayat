#!/usr/bin/env python3
"""Fail the build if legacy fonts return to the final APK."""
from pathlib import Path
import json
import sys
import zipfile

apk = Path(sys.argv[1] if len(sys.argv) > 1 else
           "build/app/outputs/flutter-apk/app-release.apk")
if not apk.is_file():
    raise SystemExit(f"Release APK is missing: {apk}")
with zipfile.ZipFile(apk) as archive:
    names = set(archive.namelist())
    forbidden = [
        name for name in names
        if name.startswith("assets/flutter_assets/packages/qcf_quran/")
    ]
    if forbidden:
        raise SystemExit(
            f"Legacy qcf_quran assets are still bundled ({len(forbidden)} files)"
        )
    required = (
        "assets/flutter_assets/assets/fonts/Alexandria-VariableFont_wght.ttf",
        "assets/flutter_assets/assets/fonts/OFL.txt",
        "assets/flutter_assets/assets/fonts/kfgqpc_uthmanic_hafs_v22.ttf",
        "assets/flutter_assets/packages/mushaf_text/assets/mushaf/hafs.tsv",
        "assets/flutter_assets/packages/mushaf_text/assets/mushaf/layout.txt",
        "assets/flutter_assets/FontManifest.json",
    )
    for name in required:
        if name not in names:
            raise SystemExit(f"Required release asset is missing: {name}")
    old_package_font = (
        "assets/flutter_assets/packages/mushaf_text/assets/mushaf/uthmanic_hafs.ttf"
    )
    if old_package_font in names:
        raise SystemExit("The old mushaf_text version-0.18 font is still bundled")
    font_manifest = json.loads(
        archive.read("assets/flutter_assets/FontManifest.json").decode("utf-8")
    )
    families = {item.get("family") for item in font_manifest}
    if "Alexandria" not in families:
        raise SystemExit("Alexandria UI font is missing from the final APK FontManifest")
    if "KFGQPCUthmanicHafsV22" not in families:
        raise SystemExit("V22 is missing from the final APK FontManifest")
    if "packages/mushaf_text/MushafHafs" in families:
        raise SystemExit("The legacy MushafHafs package font is still registered")
    required_abis = {"arm64-v8a"}
    bundled_abis = {
        name.split("/")[1]
        for name in names
        if name.startswith("lib/") and len(name.split("/")) > 2
    }
    if bundled_abis != required_abis:
        raise SystemExit(
            f"Expected only arm64-v8a libraries; found: {sorted(bundled_abis)}"
        )

size = apk.stat().st_size
if size > 40 * 1024 * 1024:
    raise SystemExit(
        f"arm64-only APK remains unexpectedly large: {size / 1024 / 1024:.1f} MiB"
    )
print(
    f"Clean APK verified: {size / 1024 / 1024:.1f} MiB; Alexandria UI + V22 Mushaf fonts registered; "
    "no qcf_quran assets or legacy MushafHafs font; arm64-v8a only."
)
