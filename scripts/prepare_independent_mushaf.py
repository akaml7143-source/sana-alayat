#!/usr/bin/env python3
"""Build an independent, word-preserving 604-page Quran reflow from Tanzil text.

No external Mushaf page maps, QPC fonts, scanned pages, or King Fahd assets
are used. Pages 1-2 contain 8 rows; pages 3-604 contain exactly 15 rows.
Words remain intact and are traceable to their original surah/ayah.
"""
from __future__ import annotations

import argparse
import bisect
import json
import math
import unicodedata
from collections import Counter
from pathlib import Path

SURAH_NAMES = [
    "الفاتحة", "البقرة", "آل عمران", "النساء", "المائدة", "الأنعام",
    "الأعراف", "الأنفال", "التوبة", "يونس", "هود", "يوسف", "الرعد",
    "إبراهيم", "الحجر", "النحل", "الإسراء", "الكهف", "مريم", "طه",
    "الأنبياء", "الحج", "المؤمنون", "النور", "الفرقان", "الشعراء",
    "النمل", "القصص", "العنكبوت", "الروم", "لقمان", "السجدة", "الأحزاب",
    "سبأ", "فاطر", "يس", "الصافات", "ص", "الزمر", "غافر", "فصلت",
    "الشورى", "الزخرف", "الدخان", "الجاثية", "الأحقاف", "محمد", "الفتح",
    "الحجرات", "ق", "الذاريات", "الطور", "النجم", "القمر", "الرحمن",
    "الواقعة", "الحديد", "المجادلة", "الحشر", "الممتحنة", "الصف",
    "الجمعة", "المنافقون", "التغابن", "الطلاق", "التحريم", "الملك",
    "القلم", "الحاقة", "المعارج", "نوح", "الجن", "المزمل", "المدثر",
    "القيامة", "الإنسان", "المرسلات", "النبأ", "النازعات", "عبس",
    "التكوير", "الانفطار", "المطففين", "الانشقاق", "البروج", "الطارق",
    "الأعلى", "الغاشية", "الفجر", "البلد", "الشمس", "الليل", "الضحى",
    "الشرح", "التين", "العلق", "القدر", "البينة", "الزلزلة", "العاديات",
    "القارعة", "التكاثر", "العصر", "الهمزة", "الفيل", "قريش", "الماعون",
    "الكوثر", "الكافرون", "النصر", "المسد", "الإخلاص", "الفلق", "الناس",
]
EXPECTED_VERSES = 6236
EXPECTED_PAGES = 604
EXPECTED_TOTAL_ROWS = 8 * 2 + 15 * 602
PRELUDE_VERSES = 7  # Al-Fatihah and the first seven Al-Baqarah ayahs


def parse_text(path: Path) -> list[tuple[int, int, str]]:
    records: list[tuple[int, int, str]] = []
    seen: set[tuple[int, int]] = set()
    for line_number, line in enumerate(
        path.read_text(encoding="utf-8-sig").splitlines(), 1
    ):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split("|", 2)
        if len(parts) != 3:
            raise SystemExit(f"Invalid Tanzil record on line {line_number}")
        surah, ayah = int(parts[0]), int(parts[1])
        text = parts[2].strip()
        key = (surah, ayah)
        if not (1 <= surah <= 114) or ayah < 1 or not text:
            raise SystemExit(f"Invalid or empty verse record {surah}:{ayah}")
        if key in seen:
            raise SystemExit(f"Duplicate Tanzil verse {surah}:{ayah}")
        seen.add(key)
        records.append((surah, ayah, text))

    if len(records) != EXPECTED_VERSES:
        raise SystemExit(
            f"Expected {EXPECTED_VERSES} Tanzil verses; found {len(records)}"
        )
    if records[0][:2] != (1, 1) or records[-1][:2] != (114, 6):
        raise SystemExit("Tanzil text does not begin at 1:1 and end at 114:6")
    for previous, current in zip(records, records[1:]):
        if current[:2] <= previous[:2]:
            raise SystemExit("Tanzil verses are not in canonical surah/ayah order")
    return records


def word_weight(value: str) -> int:
    """Approximate visible Arabic width while ignoring combining marks."""
    weight = 0
    for char in unicodedata.normalize("NFKD", value):
        category = unicodedata.category(char)
        if category in ("Mn", "Me", "Cf") or char == "ـ" or char.isspace():
            continue
        weight += 1
    return max(1, weight) + 1  # include an inter-word gap


def make_words(surah: int, ayah: int, verse_text: str) -> list[dict]:
    parts = verse_text.split()
    if not parts:
        raise SystemExit(f"Verse {surah}:{ayah} has no words")
    return [
        {
            "text": part,
            "surah": surah,
            "verse": ayah,
            "endVerse": index == len(parts) - 1,
        }
        for index, part in enumerate(parts)
    ]


def line_row(words: list[dict]) -> dict:
    if not words:
        raise SystemExit("Refusing to create an empty Quran text row")
    return {"type": "text", "words": words}


def split_balanced(words: list[dict], line_count: int) -> list[dict]:
    """Partition contiguous whole-word tokens into exactly line_count rows."""
    if line_count < 1 or line_count > len(words):
        raise SystemExit(
            f"Cannot split {len(words)} whole words into {line_count} non-empty rows"
        )
    weights = [word_weight(word["text"]) for word in words]
    prefix = [0]
    for weight in weights:
        prefix.append(prefix[-1] + weight)

    total_weight = prefix[-1]
    output: list[dict] = []
    start = 0
    for line_index in range(line_count):
        remaining_lines = line_count - line_index
        if remaining_lines == 1:
            end = len(words)
        else:
            low = start + 1
            high = len(words) - (remaining_lines - 1)
            target = total_weight * (line_index + 1) / line_count
            candidate = bisect.bisect_left(prefix, target, low, high + 1)
            choices = [index for index in (candidate - 1, candidate) if low <= index <= high]
            end = min(choices, key=lambda index: (abs(prefix[index] - target), index))
        output.append(line_row(words[start:end]))
        start = end

    if start != len(words) or len(output) != line_count:
        raise SystemExit("Internal balanced-line partition error")
    return output


def allocate_line_counts(groups: list[list[dict]], target: int) -> list[int]:
    """Allocate an exact number of text rows proportionally by visible word width."""
    weights = [sum(word_weight(word["text"]) for word in group) for group in groups]
    if any(not group for group in groups) or target < len(groups):
        raise SystemExit("Not enough text rows to give each surah a non-empty row")

    total_weight = sum(weights)
    quotas = [target * weight / total_weight for weight in weights]
    counts = [max(1, math.floor(quota)) for quota in quotas]

    while sum(counts) > target:
        candidates = [i for i, count in enumerate(counts) if count > 1]
        if not candidates:
            raise SystemExit("Cannot reduce line allocation to requested total")
        index = max(candidates, key=lambda i: (counts[i] - quotas[i], counts[i]))
        counts[index] -= 1

    while sum(counts) < target:
        candidates = [
            i for i, count in enumerate(counts) if count < len(groups[i])
        ]
        if not candidates:
            raise SystemExit("Not enough words for requested number of rows")
        index = max(candidates, key=lambda i: (quotas[i] - counts[i], weights[i]))
        counts[index] += 1

    if sum(counts) != target:
        raise SystemExit("Line allocation did not reach the exact target")
    return counts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True, type=Path)
    parser.add_argument("--output", default="assets/madinah_pages.json", type=Path)
    args = parser.parse_args()

    records = parse_text(args.text)
    by_surah: dict[int, list[tuple[int, str]]] = {number: [] for number in range(1, 115)}
    verses: dict[str, str] = {}
    expected_word_sequence: list[tuple[int, int, str]] = []
    for surah, ayah, verse_text in records:
        by_surah[surah].append((ayah, verse_text))
        verses[f"{surah}:{ayah}"] = verse_text
        expected_word_sequence.extend((surah, ayah, word) for word in verse_text.split())

    # The two opening pages are intentionally kept as compact exceptions:
    # page 1 = surah title + seven Al-Fatihah ayah rows;
    # page 2 = surah title + seven opening Al-Baqarah ayah rows.
    page_one = [{"type": "header", "text": "سُورَةُ الْفَاتِحَةِ"}]
    fatiha_words: list[dict] = []
    for ayah, verse_text in by_surah[1]:
        fatiha_words.extend(make_words(1, ayah, verse_text))
    page_one.extend(split_balanced(fatiha_words, 7))

    page_two = [{"type": "header", "text": "سُورَةُ الْبَقَرَةِ"}]
    opening_baqarah_words: list[dict] = []
    for ayah, verse_text in by_surah[2][:PRELUDE_VERSES]:
        opening_baqarah_words.extend(make_words(2, ayah, verse_text))
    page_two.extend(split_balanced(opening_baqarah_words, 7))

    if len(page_one) != 8 or len(page_two) != 8:
        raise SystemExit(
            f"Opening-page exception mismatch: page1={len(page_one)}, page2={len(page_two)}"
        )

    # Remaining pages are independently reflowed from the Uthmani text.
    # The first two surah titles are already on pages 1 and 2. Every later
    # surah contributes one title row; all verse words, including the
    # opening Basmala where present, remain in the Tanzil text stream.
    groups: list[tuple[int, list[dict]]] = []
    remaining_baqarah: list[dict] = []
    for ayah, verse_text in by_surah[2][PRELUDE_VERSES:]:
        remaining_baqarah.extend(make_words(2, ayah, verse_text))
    groups.append((2, remaining_baqarah))

    for surah in range(3, 115):
        group: list[dict] = []
        for ayah, verse_text in by_surah[surah]:
            group.extend(make_words(surah, ayah, verse_text))
        groups.append((surah, group))

    # Pages 3-604 have 9,030 rows. There are 112 remaining surah-title rows,
    # leaving exactly 8,918 whole-word text rows.
    remaining_total_rows = 15 * 602
    header_rows = len(groups) - 1
    required_text_rows = remaining_total_rows - header_rows
    row_counts = allocate_line_counts([group for _, group in groups], required_text_rows)

    remaining_rows: list[dict] = []
    for (surah, words), number_of_lines in zip(groups, row_counts):
        if surah != 2:
            remaining_rows.append({
                "type": "header",
                "text": f"سُورَةُ {SURAH_NAMES[surah - 1]}",
            })
        remaining_rows.extend(split_balanced(words, number_of_lines))

    if len(remaining_rows) != remaining_total_rows:
        raise SystemExit(
            f"Expected {remaining_total_rows} rows for pages 3-604; got {len(remaining_rows)}"
        )

    raw_pages: list[list[dict]] = [page_one, page_two]
    for offset in range(0, len(remaining_rows), 15):
        raw_pages.append(remaining_rows[offset:offset + 15])

    if len(raw_pages) != EXPECTED_PAGES:
        raise SystemExit(f"Expected 604 pages; generated {len(raw_pages)}")

    # Map each ayah to the first page on which its words appear, and verify
    # that every source word occurs once and in the original canonical order.
    verse_pages: dict[str, int] = {}
    actual_word_sequence: list[tuple[int, int, str]] = []
    end_markers: Counter[tuple[int, int]] = Counter()
    pages: list[dict] = []
    for page_number, lines in enumerate(raw_pages, 1):
        expected_rows = 8 if page_number <= 2 else 15
        if len(lines) != expected_rows:
            raise SystemExit(
                f"Page {page_number} has {len(lines)} rows; expected {expected_rows}"
            )
        for line in lines:
            if line["type"] == "header":
                continue
            if line["type"] != "text" or not line.get("words"):
                raise SystemExit(f"Invalid or empty row on page {page_number}")
            for word in line["words"]:
                surah, ayah, text = word["surah"], word["verse"], word["text"]
                verse_pages.setdefault(f"{surah}:{ayah}", page_number)
                actual_word_sequence.append((surah, ayah, text))
                if word["endVerse"]:
                    end_markers[(surah, ayah)] += 1
        pages.append({"page": page_number, "lines": lines})

    if actual_word_sequence != expected_word_sequence:
        raise SystemExit(
            "Quran word-integrity check failed: generated words differ from Tanzil order/text"
        )
    if len(verse_pages) != EXPECTED_VERSES:
        raise SystemExit(
            f"Verse-page map incomplete: {len(verse_pages)}/{EXPECTED_VERSES}"
        )
    if len(end_markers) != EXPECTED_VERSES or any(
        end_markers[(surah, ayah)] != 1 for surah, ayah, _ in records
    ):
        raise SystemExit("Ayah-end marker integrity check failed")

    payload = {
        "format": 2,
        "textSource": "Tanzil Uthmani Quran text, Version 1.1, CC BY 3.0",
        "layoutSource": "Independent 604-page reflow generated from Tanzil verse text; no external Mushaf page map",
        "rendering": "Plain Arabic Uthmani text; no QPC glyphs, King Fahd fonts, or King Fahd assets",
        "pages": pages,
        "verses": verses,
        "versePages": verse_pages,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(
        f"Verified {len(pages)} pages, 8 rows on pages 1-2, 15 rows on pages 3-604, "
        f"{len(actual_word_sequence)} original whole-word tokens, "
        f"{len(verse_pages)} verses, and {len(end_markers)} ayah-end markers."
    )


if __name__ == "__main__":
    main()
