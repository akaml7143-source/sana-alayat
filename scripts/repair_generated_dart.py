#!/usr/bin/env python3
"""Repair generated Dart string/constructor defects before analysis."""
from pathlib import Path

path = Path("lib/main.dart")
source = path.read_text(encoding="utf-8")


def replace_if_present(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count > 1:
        raise SystemExit(f"{label}: found {count} occurrences; refusing ambiguous repair")
    if count == 1:
        source = source.replace(old, new, 1)


# Older generator output expanded '\n\n' into literal newlines inside a Dart string.
broken_license = "return databaseLicense + '" + "\n\n" + "' + openItiLicense;"
valid_license = r"return databaseLicense + '\n\n' + openItiLicense;"
replace_if_present(broken_license, valid_license, "repair tafsir license separator")

# Keep the renamed OpenITI widget's constructor identical to its class name.
replace_if_present(
    "  const _EmbeddedTafsirAyahPanel({required this.surah, required this.ayah});",
    "  const _OpenItiTafsirAyahPanel({required this.surah, required this.ayah});",
    "repair OpenITI panel constructor",
)

# A radio installer wrote the two characters backslash+n outside the Text call.
replace_if_present(r"Text(\n", "Text(\n", "repair radio footer Text call")

# just_audio exposes positionStream in the pinned dependency version.
replace_if_present(
    ".createPositionStream(interval: const Duration(milliseconds: 160))",
    ".positionStream",
    "repair position stream API",
)

if r"Text(\n" in source:
    raise SystemExit("Malformed literal Text(\\n remains in generated Dart.")
if "createPositionStream(interval:" in source:
    raise SystemExit("Unsupported createPositionStream interval remains.")
path.write_text(source, encoding="utf-8")
print("Generated Dart source repairs verified.")
