#!/usr/bin/env python3
"""Fail early on empty/corrupt tracked sources and embedded build archives."""
from __future__ import annotations

import ast
import base64
import hashlib
import io
import lzma
import re
import subprocess
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(".")
tracked = subprocess.run(
    ["git", "ls-files", "-z"], check=True, capture_output=True
).stdout.decode("utf-8").split("\0")
tracked = [item for item in tracked if item]

missing = [name for name in tracked if not (ROOT / name).exists()]
if missing:
    raise SystemExit("Tracked files missing from checkout: " + ", ".join(missing))

empty = [
    name for name in tracked
    if (ROOT / name).is_file() and (ROOT / name).stat().st_size == 0
]
if empty:
    raise SystemExit("Empty tracked files require repair/removal: " + ", ".join(empty))

for name in tracked:
    path = ROOT / name
    if not path.is_file():
        continue
    if path.suffix in {".py", ".dart", ".md", ".yml", ".yaml", ".txt"}:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise SystemExit(f"Invalid UTF-8 text file: {name}: {exc}") from exc
        if path.suffix == ".py":
            try:
                ast.parse(text, filename=name)
            except SyntaxError as exc:
                raise SystemExit(f"Python syntax error in {name}: {exc}") from exc

def decode_b64(path: str) -> bytes:
    raw = re.sub(r"\s+", "", (ROOT / path).read_text(encoding="ascii"))
    try:
        return base64.b64decode(raw, validate=True)
    except Exception as exc:
        raise SystemExit(f"Invalid base64 archive {path}: {exc}") from exc

def verify_zip_bytes(path: str, required: set[str]) -> None:
    payload = decode_b64(path)
    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise SystemExit(f"Duplicate paths in {path}")
            damaged = archive.testzip()
            if damaged:
                raise SystemExit(f"Corrupt member in {path}: {damaged}")
            absent = required.difference(names)
            if absent:
                raise SystemExit(f"Missing members in {path}: {sorted(absent)}")
    except zipfile.BadZipFile as exc:
        raise SystemExit(f"Corrupt ZIP archive {path}: {exc}") from exc

verify_zip_bytes(
    "source/sana_alayat.zip.b64",
    {
        "sana_alayat/lib/main.dart",
        "sana_alayat/lib/tajweed.dart",
        "sana_alayat/pubspec.yaml",
    },
)
verify_zip_bytes(
    "source/plain_madinah_bundle.zip.b64",
    {
        "scripts/prepare_plain_madinah.py",
        "DATA_SOURCES.md",
    },
)
with zipfile.ZipFile(io.BytesIO(decode_b64("source/plain_madinah_bundle.zip.b64"))) as plain_bundle:
    if not any(name.startswith("templates/") and name.endswith(".dart") for name in plain_bundle.namelist()):
        raise SystemExit("Plain Madinah archive has no Dart template under templates/")

for path in (
    "scripts/patch_sana_followup_parts",
    "scripts/settings_patch_parts",
):
    parts = sorted((ROOT / path).glob("part*.b64"))
    if not parts:
        raise SystemExit(f"Missing compressed patch parts: {path}")
    packed = b"".join(
        re.sub(rb"\s+", b"", part.read_bytes()) for part in parts
    )
    try:
        lzma.decompress(base64.b64decode(packed, validate=True))
    except Exception as exc:
        raise SystemExit(f"Corrupt split XZ patch in {path}: {exc}") from exc

for path in ("scripts/replace_home_with_html_design.py.xz",):
    try:
        lzma.decompress((ROOT / path).read_bytes())
    except Exception as exc:
        raise SystemExit(f"Corrupt XZ script archive {path}: {exc}") from exc

try:
    with tarfile.open(ROOT / "scripts/requested_ui_patches.tar.xz", "r:xz") as archive:
        if not archive.getmembers():
            raise SystemExit("Requested UI patch archive is unexpectedly empty")
except Exception as exc:
    raise SystemExit(f"Corrupt requested UI patch archive: {exc}") from exc

print(
    f"REPOSITORY_INTEGRITY_OK: {len(tracked)} tracked paths; "
    "no missing or zero-byte files; Python syntax and embedded ZIP/XZ/TAR archives verified."
)
