#!/usr/bin/env python3
"""Generate exact 604-page QPC V2 line layout for the native QCF renderer.

Source dataset: https://github.com/zonetecde/mushaf-layout
Only line/word glyph placement metadata is used. Existing in-app QCF page fonts
and Quran text interactions remain the rendering source.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

root = Path(".")
checkout = Path("/tmp/sana-mushaf-layout")
if not (checkout / ".git").exists():
    subprocess.run([
        "git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
        "https://github.com/zonetecde/mushaf-layout.git", str(checkout)
    ], check=True)
subprocess.run(
    ["git", "-C", str(checkout), "sparse-checkout", "set", "mushaf"],
    check=True,
)

pages = {}
for page in range(1, 605):
    candidates = list((checkout / "mushaf").rglob(f"page-{page:03d}.json"))
    if not candidates:
        raise SystemExit(f"Missing authoritative layout for page {page}")
    # Prefer the QPC2 mapping, which matches the page-specific QCF glyph stream.
    source = next((path for path in candidates if "QPC2" in path.parts), candidates[0])
    payload = json.loads(source.read_text(encoding="utf-8"))
    rows = []
    for line in payload.get("lines", []):
        kind = line.get("type")
        if kind == "surah-header":
            rows.append({"t": "h", "s": int(line["surah"])})
        elif kind == "basmala":
            rows.append({"t": "b"})
        elif kind == "text":
            words = []
            for word in line.get("words", []):
                location = word.get("location", "")
                parts = location.split(":")
                glyph = word.get("qpcV2", "")
                if len(parts) != 3 or not glyph:
                    raise SystemExit(
                        f"Invalid QPC word mapping on page {page}: {location}"
                    )
                is_verse_end = bool(re.search(r"\s+[٠-٩]+$", word.get("word", "")))
                words.append([int(parts[0]), int(parts[1]), glyph, is_verse_end])
            if not words:
                raise SystemExit(f"Empty text row on page {page}")
            rows.append({"t": "x", "w": words})
        else:
            raise SystemExit(f"Unknown line type {kind!r} on page {page}")
    expected = 8 if page <= 2 else 15
    if len(rows) != expected:
        raise SystemExit(f"Page {page} has {len(rows)} layout rows; expected {expected}")
    pages[page] = rows

out = Path("build/generated/qcf_mushaf_line_layout.dart")
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", encoding="utf-8") as file:
    file.write("// Generated from zonetecde/mushaf-layout; do not edit manually.\n")
    file.write("// Exact Madani Mushaf QPC V2 line and word-glyph boundaries.\n")
    file.write("const Map<int, List<Map<String, dynamic>>> qcfMushafLineLayout = {\n")
    for page, rows in pages.items():
        encoded = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
        file.write(f"  {page}: {encoded},\n")
    file.write("};\n")

print(f"Generated exact line layout for {len(pages)} pages: {out}")
