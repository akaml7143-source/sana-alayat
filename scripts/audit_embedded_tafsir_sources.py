#!/usr/bin/env python3
"""Verify and stage unchanged Arabic Shia tafsir SQLite databases under CC BY-ND 4.0."""
from pathlib import Path
import hashlib
import shutil
import sqlite3
import tarfile
import urllib.request

ROOT = Path("/tmp/sana-tafsir-audit")
ROOT.mkdir(parents=True, exist_ok=True)
BASE = "https://raw.githubusercontent.com/app-furqan/quran-app-data/496a689fa8b5c0e082352022d0ad206e0c2801a9/data/"
SOURCES = {
    "almizan_ar": {
        "archive": "tafsir_almizan_ar.db.tar.xz",
        "blob": "bbde17bfdb099bbefd2d25eb251a22546ad4b5f1",
        "database": "tafsir_almizan_ar.db",
        "output": "almizan_ar.db",
        "column": "content",
        "title": "تفسير الميزان",
    },
    "safi_ar_en_ur": {
        "archive": "tafsir_safi_ar_en_ur.db.tar.xz",
        "blob": "f7eb290f92047898adcf83beb05c11d09d772e70",
        "database": "tafsir_safi_ar.db",
        "output": "safi_ar.db",
        "column": "content",
        "title": "التفسير الصافي",
    },
    "amthal_fa_en_ur": {
        "archive": "tafsir_nemouneh_fa_en_ur.tar.xz",
        "blob": "4bc01bf7a87241aaae6bd34232be040fef5fe065",
        "database": "tafsir_namouneh.db",
        "output": "amthal_ar.db",
        "column": "content_ar",
        "title": "تفسير الأمثل — النص العربي المتاح في قاعدة البيانات",
        "note": "المستودع يصف هذا الحقل اللغوي بأنه أُنتج باستخدام الذكاء الاصطناعي؛ يعرض التطبيق النص كما ورد ولا يقدمه على أنه طبعة عربية رسمية محققة.",
    },
}

def git_blob_sha(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def download_verified_archive(spec):
    archive = ROOT / spec["archive"]
    if not archive.exists() or git_blob_sha(archive) != spec["blob"]:
        if archive.exists():
            archive.unlink()
        request = urllib.request.Request(BASE + spec["archive"], headers={"User-Agent": "Sana-AlAyat/1.0"})
        with urllib.request.urlopen(request, timeout=120) as response, archive.open("wb") as out:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)
    actual = git_blob_sha(archive)
    if actual != spec["blob"]:
        raise SystemExit(f"{spec['archive']}: source blob hash mismatch: {actual}")
    return archive

def extract_original_database(archive: Path, spec):
    extracted = ROOT / spec["archive"].replace(".tar.xz", "")
    extracted.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, "r:xz") as tar:
        matches = []
        for member in tar.getmembers():
            if member.isfile() and Path(member.name).name == spec["database"]:
                matches.append(member)
        if len(matches) != 1:
            raise SystemExit(f"{spec['archive']}: expected exactly one {spec['database']}, found {len(matches)}")
        member = matches[0]
        member.name = spec["database"]
        tar.extract(member, path=extracted, filter="data")
    database = extracted / spec["database"]
    if not database.is_file() or database.stat().st_size < 1024 * 1024:
        raise SystemExit(f"Missing or implausibly small database: {database}")
    return database

def validate_database(path: Path, spec):
    uri = f"file:{path}?mode=ro"
    with sqlite3.connect(uri, uri=True) as db:
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"ayah_mapping", "content"}.issubset(tables):
            raise SystemExit(f"{path.name}: missing ayah_mapping/content tables")
        map_columns = {row[1] for row in db.execute("PRAGMA table_info(ayah_mapping)")}
        if not {"surah_number", "ayah_number", "content_id"}.issubset(map_columns):
            raise SystemExit(f"{path.name}: unexpected ayah_mapping schema")
        content_columns = {row[1] for row in db.execute("PRAGMA table_info(content)")}
        if spec["column"] not in content_columns:
            raise SystemExit(f"{path.name}: missing Arabic field {spec['column']}")
        total = db.execute("SELECT COUNT(*) FROM ayah_mapping").fetchone()[0]
        mapped = db.execute(
            f"""SELECT COUNT(*)
                FROM ayah_mapping m JOIN content c ON c.content_id=m.content_id
                WHERE length(trim(COALESCE(c."{spec['column']}", ''))) > 0"""
        ).fetchone()[0]
        distinct = db.execute(
            "SELECT COUNT(DISTINCT surah_number || ':' || ayah_number) FROM ayah_mapping"
        ).fetchone()[0]
        sample = db.execute(
            f"""SELECT c."{spec['column']}"
                FROM ayah_mapping m JOIN content c ON c.content_id=m.content_id
                WHERE length(trim(COALESCE(c."{spec['column']}", ''))) > 0 LIMIT 1"""
        ).fetchone()
        if total != 6236 or distinct != 6236 or mapped != 6236 or not sample:
            raise SystemExit(f"{path.name}: incomplete Arabic mapping: rows={total}, distinct={distinct}, ArabicMapped={mapped}")
        sections = db.execute("SELECT COUNT(*) FROM content").fetchone()[0]
        print(f"VERIFIED {spec['title']}: bytes={path.stat().st_size}, verseMappings={total}, ArabicMappedVerses={mapped}, sections={sections}, field={spec['column']}")
        if spec.get("note"):
            print("DATA NOTE:", spec["note"])

asset_dir = Path("assets/tafsir/sqlite")
asset_dir.mkdir(parents=True, exist_ok=True)
for label, spec in SOURCES.items():
    archive = download_verified_archive(spec)
    original = extract_original_database(archive, spec)
    validate_database(original, spec)
    destination = asset_dir / spec["output"]
    shutil.copyfile(original, destination)
    if hashlib.sha256(original.read_bytes()).digest() != hashlib.sha256(destination.read_bytes()).digest():
        raise SystemExit(f"{spec['output']}: copied database differs from original")
    print(f"STAGED UNMODIFIED SQLITE: {destination} bytes={destination.stat().st_size}")

license_text = """Arabic Shia tafsir SQLite databases bundled unchanged
================================================================

Source repository: https://github.com/app-furqan/quran-app-data
Pinned source commit: 496a689fa8b5c0e082352022d0ad206e0c2801a9

Dataset licence: Creative Commons Attribution-NoDerivatives 4.0 International
https://creativecommons.org/licenses/by-nd/4.0/
Copyright (c) 2025 Furqan Apps.

Attribution: Furqan Apps, quran-app-data.
The three database files are redistributed byte-for-byte as extracted SQLite
files. No database rows or text have been edited. The original database content
and column layout are preserved.

Bundled databases:
- almizan_ar.db: Arabic Tafsir al-Mizan; author Allamah Muhammad Husayn Tabatabai.
- safi_ar.db: Arabic Tafsir al-Safi; author Mulla Muhsin Fayd Kashani.
- amthal_ar.db: Arabic content_ar field from the Tafsir Nemouneh dataset; author
  Ayatollah Naser Makarem Shirazi and scholarly team. The dataset README says
  translated content including Arabic was produced using AI. This field is
  presented as the source dataset provides it, not as a verified official Arabic edition.

The CC BY-ND licence allows redistribution of the original unmodified material
with attribution. It does not grant permission to distribute modified versions.
The source repository also cautions that its dataset licence may not grant every
right needed for every underlying work. This app does not claim endorsement by
the authors or publisher. Remove these assets or obtain separate permission if
the distribution becomes commercial or if a rightsholder objects.

The app opens these databases read-only. On first use, it copies each bundled
database from the APK assets into private application storage automatically;
the user does not download them from the network.
"""
(asset_dir / "SOURCES_AND_LICENSES.txt").write_text(license_text, encoding="utf-8")

pubspec = Path("pubspec.yaml")
pub = pubspec.read_text(encoding="utf-8")
if "  sqflite:" not in pub:
    pub = pub.replace("  pdfrx: 2.6.5\n", "  pdfrx: 2.6.5\n  sqflite: ^2.4.6\n", 1)
assets_marker = "    - assets/tafsir/openiti/catalog.json\n"
for item in (
    "    - assets/tafsir/sqlite/almizan_ar.db\n",
    "    - assets/tafsir/sqlite/safi_ar.db\n",
    "    - assets/tafsir/sqlite/amthal_ar.db\n",
    "    - assets/tafsir/sqlite/SOURCES_AND_LICENSES.txt\n",
):
    if item.strip() not in pub:
        if assets_marker not in pub:
            raise SystemExit("Could not find Flutter asset list insertion point")
        pub = pub.replace(assets_marker, assets_marker + item, 1)
pubspec.write_text(pub, encoding="utf-8")

data_sources = Path("DATA_SOURCES.md")
existing = data_sources.read_text(encoding="utf-8") if data_sources.exists() else ""
section = """
## قواعد التفاسير العربية المضمّنة — قواعد SQLite غير معدّلة

تمت إضافة قواعد الميزان والصافي والأمثل من مستودع app-furqan/quran-app-data
عند commit 496a689fa8b5c0e082352022d0ad206e0c2801a9. مجموعة البيانات مرخصة
بـ CC BY-ND 4.0؛ تبقى قواعد SQLite الأصلية كما هي مع نسبة المصدر إلى Furqan Apps
ورابط الترخيص. تحفظ القواعد داخل التطبيق وتُنسخ تلقائياً إلى مساحة التطبيق الخاصة
عند أول استعمال دون تنزيل شبكي، وتُفتح للقراءة فقط.

- الميزان العربي: 6,236 ربطاً للآيات.
- الصافي العربي: 6,236 ربطاً للآيات.
- الأمثل: حقل content_ar يحتوي النص العربي في قاعدة البيانات، مع ملاحظة أن مستودع
  البيانات يصف ترجمة/إنتاج بعض اللغات ومنها العربية بأنها مولّدة آلياً. لذلك يبيّن
  التطبيق هذه المعلومة للمستخدم ولا يصف هذا الحقل بأنه طبعة عربية رسمية محققة.
- ملفات القواعد أُدرجت كما هي دون تعديل لصفوفها أو نصوصها. مصادرها وتراخيصها
  محفوظة أيضاً في assets/tafsir/sqlite/SOURCES_AND_LICENSES.txt.

هذه الرخصة تخص إعادة توزيع قواعد البيانات كما وردت من المصدر، ولا تفسر على أنها
إذن بتعديل النصوص أو إصدار طبعات مشتقة. تُراجع الحقوق المنفصلة لأي طبعة أخرى قبل إدراجها.
"""
if "## قواعد التفاسير العربية المضمّنة — قواعد SQLite غير معدّلة" not in existing:
    data_sources.write_text(existing.rstrip() + "\n\n" + section, encoding="utf-8")

print("TAFSIR_SOURCE_AUDIT_OK: three unchanged Arabic Shia SQLite databases are bundled.")
