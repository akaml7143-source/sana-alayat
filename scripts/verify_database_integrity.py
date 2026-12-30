#!/usr/bin/env python3
"""Run structural and content-integrity checks on every bundled SQLite database."""
from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path
from urllib.parse import quote

ROOT = Path("assets")
EXPECTED_TAFSIR = {
    "almizan_ar.db": "content",
    "safi_ar.db": "content",
    "amthal_ar.db": "content_ar",
}
ARABIC_RANGE = (1, 114)

def fail(message: str) -> None:
    raise SystemExit("DATABASE_INTEGRITY_FAILED: " + message)

def inspect_database(path: Path) -> None:
    if not path.is_file() or path.stat().st_size < 1024:
        fail(f"{path}: missing or suspiciously small database")

    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    uri = "file:" + quote(str(path.resolve())) + "?mode=ro"
    try:
        with sqlite3.connect(uri, uri=True) as db:
            db.execute("PRAGMA query_only = ON")
            check = [row[0] for row in db.execute("PRAGMA integrity_check")]
            if check != ["ok"]:
                fail(f"{path}: PRAGMA integrity_check returned {check[:10]}")

            fk_errors = db.execute("PRAGMA foreign_key_check").fetchall()
            if fk_errors:
                fail(f"{path}: foreign-key violations: {fk_errors[:10]}")

            tables = {
                row[0]
                for row in db.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }

            if path.name in EXPECTED_TAFSIR:
                required_tables = {"ayah_mapping", "content"}
                if not required_tables.issubset(tables):
                    fail(f"{path}: missing tables {sorted(required_tables - tables)}")

                map_columns = {
                    row[1] for row in db.execute("PRAGMA table_info(ayah_mapping)")
                }
                required_map_columns = {"surah_number", "ayah_number", "content_id"}
                if not required_map_columns.issubset(map_columns):
                    fail(f"{path}: unexpected ayah_mapping schema")

                content_column = EXPECTED_TAFSIR[path.name]
                content_columns = {
                    row[1] for row in db.execute("PRAGMA table_info(content)")
                }
                if "content_id" not in content_columns or content_column not in content_columns:
                    fail(f"{path}: missing content_id or Arabic column {content_column}")

                total = db.execute("SELECT COUNT(*) FROM ayah_mapping").fetchone()[0]
                unique_verses = db.execute(
                    """SELECT COUNT(*) FROM (
                         SELECT surah_number, ayah_number
                         FROM ayah_mapping
                         GROUP BY surah_number, ayah_number
                       )"""
                ).fetchone()[0]
                if total != 6236 or unique_verses != 6236:
                    fail(
                        f"{path}: expected 6,236 distinct verse mappings; "
                        f"got rows={total}, unique={unique_verses}"
                    )

                invalid_coordinates = db.execute(
                    """SELECT surah_number, ayah_number
                       FROM ayah_mapping
                       WHERE surah_number < 1 OR surah_number > 114
                          OR ayah_number < 1
                       LIMIT 10"""
                ).fetchall()
                if invalid_coordinates:
                    fail(f"{path}: invalid verse coordinates {invalid_coordinates}")

                missing_links = db.execute(
                    """SELECT m.surah_number, m.ayah_number
                       FROM ayah_mapping m
                       LEFT JOIN content c ON c.content_id = m.content_id
                       WHERE c.content_id IS NULL
                       LIMIT 10"""
                ).fetchall()
                if missing_links:
                    fail(f"{path}: dangling content references {missing_links}")

                empty_arabic = db.execute(
                    f"""SELECT m.surah_number, m.ayah_number
                        FROM ayah_mapping m
                        JOIN content c ON c.content_id = m.content_id
                        WHERE length(trim(COALESCE(c."{content_column}", ''))) = 0
                        LIMIT 10"""
                ).fetchall()
                if empty_arabic:
                    fail(f"{path}: empty Arabic tafsir rows {empty_arabic}")

                coverage = db.execute(
                    """SELECT surah_number, COUNT(*) AS n,
                              MIN(ayah_number), MAX(ayah_number),
                              COUNT(DISTINCT ayah_number)
                       FROM ayah_mapping
                       GROUP BY surah_number
                       ORDER BY surah_number"""
                ).fetchall()
                if len(coverage) != 114:
                    fail(f"{path}: expected 114 surahs in mapping, found {len(coverage)}")
                for surah, count, first, last, distinct in coverage:
                    if first != 1 or last != count or distinct != count:
                        fail(
                            f"{path}: non-contiguous mapping in surah {surah}: "
                            f"count={count}, first={first}, last={last}, distinct={distinct}"
                        )

                print(
                    f"TAFSIR_DB_OK {path}: verses=6236, surahs=114, "
                    f"ArabicField={content_column}, sha256={digest}"
                )
            else:
                print(
                    f"SQLITE_DB_OK {path}: tables={len(tables)}, "
                    f"sha256={digest}"
                )
    except sqlite3.DatabaseError as exc:
        fail(f"{path}: SQLite could not read database: {exc}")

databases = sorted(
    path for path in ROOT.rglob("*")
    if path.is_file() and path.suffix.lower() in {".db", ".sqlite", ".sqlite3"}
)
if not databases:
    fail("no bundled SQLite databases were found")

missing_tafsir = set(EXPECTED_TAFSIR) - {path.name for path in databases}
if missing_tafsir:
    fail(f"missing required Arabic tafsir databases: {sorted(missing_tafsir)}")

for database in databases:
    inspect_database(database)

print(
    f"DATABASE_INTEGRITY_OK: {len(databases)} SQLite database(s) passed "
    "integrity_check, foreign_key_check, schema, verse coverage, and Arabic-content checks."
)
