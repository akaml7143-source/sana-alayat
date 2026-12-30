#!/usr/bin/env python3
"""Verify the final APK is tafsir-free and contains the complete offline tracker."""
from pathlib import Path
import hashlib
import json
import sys
import zipfile

apk = Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else "build/app/outputs/flutter-apk/app-release.apk"
)
if not apk.is_file():
    raise SystemExit(f"Release APK is missing: {apk}")

MODEL_PATH = "assets/flutter_assets/assets/model/zipformer_p_arabic_v3.int8.onnx"
MODEL_SIZE = 72705392
MODEL_SHA256 = "6a5ddafa9c5e5c01260d30264031b341785bdc152e9ef1d569b41c8c278508eb"

with zipfile.ZipFile(apk) as archive:
    names = set(archive.namelist())

    forbidden_prefixes = (
        "assets/flutter_assets/assets/tafsir/",
        "assets/flutter_assets/packages/quran_tarteel/",
        "assets/flutter_assets/packages/quran_tarteel",
        "assets/flutter_assets/packages/qcf_quran/",
    )
    forbidden = [
        name for name in names
        if any(name.startswith(prefix) for prefix in forbidden_prefixes)
        or (name.startswith("assets/flutter_assets/") and name.lower().endswith(".db"))
    ]
    if forbidden:
        sample = ", ".join(sorted(forbidden)[:8])
        raise SystemExit(
            "Removed tafsir/legacy assets remain in the release APK: " + sample
        )

    required = (
        "assets/flutter_assets/assets/fonts/Alexandria-VariableFont_wght.ttf",
        "assets/flutter_assets/assets/fonts/OFL.txt",
        "assets/flutter_assets/assets/fonts/kfgqpc_uthmanic_hafs_v22.ttf",
        "assets/flutter_assets/packages/mushaf_text/assets/mushaf/hafs.tsv",
        "assets/flutter_assets/packages/mushaf_text/assets/mushaf/layout.txt",
        "assets/flutter_assets/FontManifest.json",
        MODEL_PATH,
        "assets/flutter_assets/packages/recite_quran/assets/model/ordered_quran_phonemes.json",
        "assets/flutter_assets/packages/recite_quran/assets/model/tokens.txt",
        "assets/flutter_assets/packages/recite_quran/assets/model/ph_index.npy",
        "assets/flutter_assets/packages/recite_quran/assets/model/ref_norm_ph.txt",
    )
    for name in required:
        if name not in names:
            raise SystemExit(f"Required release asset is missing: {name}")

    model = archive.read(MODEL_PATH)
    if len(model) != MODEL_SIZE:
        raise SystemExit(
            f"Offline ASR model size is wrong: {len(model)} bytes; expected {MODEL_SIZE}"
        )
    digest = hashlib.sha256(model).hexdigest()
    if digest != MODEL_SHA256:
        raise SystemExit(f"Offline ASR model checksum mismatch: {digest}")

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
if size > 250 * 1024 * 1024:
    raise SystemExit(
        f"arm64-only APK is unexpectedly large: {size / 1024 / 1024:.1f} MiB"
    )

print(
    f"Clean APK verified: {size / 1024 / 1024:.1f} MiB; "
    "no tafsir, SQLite tafsir databases, or quran_tarteel assets; "
    "offline Zipformer model SHA-256 and model data verified; "
    "Alexandria + KFGQPC V22 fonts verified; arm64-v8a only."
)
