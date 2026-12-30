#!/usr/bin/env python3
"""Install and enforce the user's sole Quran display font: KFGQPC Uthmanic Hafs V22."""
from pathlib import Path
import re
import shutil

root = Path(".")
source_font = root / "uthmanic-hafs-v22.ttf"
asset_font = root / "assets/fonts/kfgqpc_uthmanic_hafs_v22.ttf"
pubspec = root / "pubspec.yaml"
reader = root / "lib/widgets/mushaf_page.dart"
family = "KFGQPCUthmanicHafsV22"

for path in (source_font, pubspec, reader):
    if not path.is_file():
        raise SystemExit(f"Required font integration input is missing: {path}")

asset_font.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(source_font, asset_font)
if asset_font.stat().st_size < 100_000:
    raise SystemExit("KFGQPC V22 font asset is unexpectedly small or incomplete")

yaml = pubspec.read_text(encoding="utf-8")
flutter_match = re.search(r"(?m)^flutter:\s*$", yaml)
if not flutter_match:
    raise SystemExit("pubspec.yaml has no flutter section")
font_block = (
    f"  fonts:\n"
    f"    - family: {family}\n"
    f"      fonts:\n"
    f"        - asset: assets/fonts/kfgqpc_uthmanic_hafs_v22.ttf\n"
)
if not re.search(r"(?m)^\s*-\s*family:\s*" + re.escape(family) + r"\s*$", yaml):
    if re.search(r"(?m)^  fonts:\s*$", yaml):
        yaml = re.sub(
            r"(?m)^(  fonts:\s*\n)",
            r"\1" + f"    - family: {family}\n"
            + "      fonts:\n"
            + "        - asset: assets/fonts/kfgqpc_uthmanic_hafs_v22.ttf\n",
            yaml,
            count=1,
        )
    else:
        insert_at = flutter_match.end()
        yaml = yaml[:insert_at] + "\n" + font_block + yaml[insert_at:]
pubspec.write_text(yaml, encoding="utf-8")

source = reader.read_text(encoding="utf-8")
# Remove any former family declaration, then apply the V22 family consistently
# to every TextStyle in this Quran-only widget (not the app-wide UI).
source = re.sub(r"fontFamily\s*:\s*(['\"])[^'\"]+\1\s*,?\s*", "", source)
source, count = re.subn(
    r"(?<![\w.])((?:const\s+)?TextStyle)\(",
    lambda match: match.group(1) + f"(fontFamily: '{family}', ",
    source,
)
if count == 0:
    raise SystemExit("No TextStyle constructor found in Mushaf page renderer; refusing a silent no-op")
if re.search(r"TextStyle\((?!fontFamily\s*:)", source):
    raise SystemExit("A Mushaf TextStyle was not assigned the KFGQPC V22 family")
if source.count(f"fontFamily: '{family}'") != count:
    raise SystemExit("KFGQPC V22 font assignment count is inconsistent")
reader.write_text(source, encoding="utf-8")

print(f"Installed KFGQPC V22 ({asset_font.stat().st_size} bytes) and assigned it to {count} Mushaf text styles.")
