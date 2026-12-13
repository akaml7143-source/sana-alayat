#!/usr/bin/env python3
"""Inspect the exact licensed Arabic Shia tafsir database archives."""
from pathlib import Path
import hashlib
import sqlite3
import tarfile
import urllib.request

ROOT = Path("/tmp/sana-tafsir-audit")
ROOT.mkdir(parents=True, exist_ok=True)
BASE = "https://raw.githubusercontent.com/app-furqan/quran-app-data/496a689fa8b5c0e082352022d0ad206e0c2801a9/data/"
SOURCES = {
    "almizan_ar": ("tafsir_almizan_ar.db.tar.xz", "bbde17bfdb099bbefd2d25eb251a22546ad4b5f1"),
    "safi_ar_en_ur": ("tafsir_safi_ar_en_ur.db.tar.xz", "f7eb290f92047898adcf83beb05c11d09d772e70"),
    "amthal_fa_en_ur": ("tafsir_nemouneh_fa_en_ur.tar.xz", "4bc01bf7a87241aaae6bd34232be040fef5fe065"),
}

def git_blob_sha(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

for label, (filename, expected_sha) in SOURCES.items():
    archive = ROOT / filename
    if not archive.exists():
        request = urllib.request.Request(BASE + filename, headers={"User-Agent": "Sana-AlAyat/1.0"})
        with urllib.request.urlopen(request, timeout=90) as response, archive.open("wb") as out:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)
    actual_sha = git_blob_sha(archive)
    if actual_sha != expected_sha:
        raise SystemExit(f"{filename}: source blob hash mismatch {actual_sha}")
    print(f"SOURCE {label}: {filename}, bytes={archive.stat().st_size}, verified_git_blob={actual_sha}")
    extracted = ROOT / label
    extracted.mkdir(exist_ok=True)
    with tarfile.open(archive, "r:xz") as tar:
        members = [m for m in tar.getmembers() if m.isfile()]
        for m in members:
            print(f"  MEMBER {m.name} bytes={m.size}")
            # Only extract database/data files from the pinned source archive.
            if m.name.lower().endswith((".db", ".sqlite", ".sqlite3")):
                m.name = Path(m.name).name
                tar.extract(m, path=extracted, filter="data")
    databases = list(extracted.glob("*.db")) + list(extracted.glob("*.sqlite*"))
    for database in databases:
        print(f"  DATABASE {database.name} bytes={database.stat().st_size}")
        with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as connection:
            tables = connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()
            for (table,) in tables:
                columns = connection.execute(f'PRAGMA table_info("{table}")').fetchall()
                count = connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
                print("    TABLE", table, "rows=", count, "columns=", [c[1] for c in columns])
                if count:
                    row = connection.execute(f'SELECT * FROM "{table}" LIMIT 1').fetchone()
                    print("      SAMPLE", repr(row)[:700])
print("TAFSIR_SOURCE_AUDIT_OK")
