#!/usr/bin/env python3
"""Fail closed when the requested offline tafsir, radio, or ayah actions regress."""
from pathlib import Path
import re
import sys

main = Path("lib/main.dart")
if not main.is_file():
    raise SystemExit("Generated lib/main.dart is missing")
source = main.read_text(encoding="utf-8")
pubspec = Path("pubspec.yaml").read_text(encoding="utf-8")

def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("FEATURE CONTRACT FAILED: " + message)

# One shared native player; no embedded web pages or external navigation.
station_ids = [
    "alseraj_quran",
    "cairo_quran",
    "lebanon_quran",
    "iran_radio_quran",
    "rawda_hussainiya",
    "alkafeel_radio",
    "al_furqan_radio",
    "dar_alquran_audio",
]
for station_id in station_ids:
    require(re.search(r"id:\s*['\"]" + re.escape(station_id) + r"['\"]", source) is not None,
            "Radio station was removed from the catalog: " + station_id)
require("class QuranRadioPage" in source, "The radio page is missing")
require("quranRadioPlayer" in source and "_playStation(" in source,
        "The common in-app audio player is missing")
for forbidden in ("OfficialRadioWebPage", "WebViewWidget", "WebViewController",
                  "websiteUrl", "package:webview_flutter/"):
    require(forbidden not in source and forbidden not in pubspec,
            "External/WebView radio navigation remains: " + forbidden)

# Long-press actions required by the user.
for action in ("معاني الكلمات", "التفسير", "استماع الآية"):
    require(action in source, "Missing long-press action: " + action)
require("_playSingleAyah(" in source, "Single-ayah playback implementation is missing")
require("ayah-timings" in source, "Ayah timing source is missing")
require("quranRadioPlayer.positionStream" in source or ".positionStream" in source,
        "Single-ayah stop position listener is missing")

# Offline local tafsir databases and OpenITI books.
for token in ("LocalArabicTafsirDatabase", "LocalArabicTafsirBookPage",
              "EmbeddedShiaTafsirLibraryPage", "SOURCES_AND_LICENSES.txt"):
    require(token in source, "Offline tafsir reader contract is missing: " + token)
for filename in ("almizan_ar.db", "amthal_ar.db", "safi_ar.db"):
    require(Path("assets/tafsir/sqlite", filename).is_file(),
            "SQLite tafsir asset was not staged: " + filename)
for filename in ("safi.txt.gz", "qummi.txt.gz", "tibyan.txt.gz",
                 "noor_thaqalayn.txt.gz", "ayyashi.txt.gz"):
    require(Path("assets/tafsir/openiti/books", filename).is_file(),
            "OpenITI tafsir asset was not staged: " + filename)
require(Path("assets/tafsir/openiti/catalog.json").is_file(),
        "OpenITI catalog is missing")
require(Path("assets/tafsir/openiti/verse_index.json.gz").is_file(),
        "OpenITI verse index is missing")

# The offline SQLite copy is read-only and PDF download UI has been removed.
require("readOnly: true" in source, "Local tafsir databases are not opened read-only")
require("pdfrx" not in source and "pdfrx:" not in pubspec,
        "Legacy PDF reader dependency remains")
require(not Path("assets/tafsir/pdfs").exists(),
        "Obsolete downloaded PDF directory remains")

# Confirm only the old, unused Android scaffold has been removed; source archives
# and checksummed installers are intentionally retained for reproducible builds.
for obsolete in ("app/build.gradle",
                 "app/src/main/AndroidManifest.xml",
                 "app/src/main/java/com/sanaalayat/app/MainActivity.kt",
                 "build.gradle", "settings.gradle", "gradle.properties"):
    require(not Path(obsolete).exists(), "Legacy unused Android scaffold remains: " + obsolete)


license_path = Path("assets/tafsir/openiti/SOURCES_AND_LICENSES.txt")
if not license_path.is_file():
    raise SystemExit("OpenITI attribution and licence file is missing")
license_text = license_path.read_text(encoding="utf-8")
for term in ("OpenITI", "CC BY-NC-SA 4.0", "غير التجاري"):
    require(term in license_text, "OpenITI licence notice does not contain: " + term)

print("FEATURE_CONTRACTS_OK")
print("Radio catalog retained:", len(station_ids), "stations; one in-app player; no WebView")
print("Long-press actions include meanings, tafsir, and exact-ayah playback")
print("Offline tafsir assets present: 3 SQLite books + 5 OpenITI texts")
print("Legacy unused Android scaffold and PDF reader removed")
