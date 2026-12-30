#!/usr/bin/env python3
"""Compare the bundled KFGQPC Hafs text with the pinned Tanzil Uthmani reference."""
from pathlib import Path
from urllib.parse import urlparse
import json
import unicodedata

source_path = Path('/tmp/tanzil/data/quran-uthmani.txt')
config_path = Path('.dart_tool/package_config.json')
if not source_path.is_file() or not config_path.is_file():
    raise SystemExit('Pinned Tanzil source or Dart package config is missing.')

records = {}
for line in source_path.read_text(encoding='utf-8-sig').splitlines():
    parts = line.split('|', 2)
    if len(parts) != 3 or not parts[0].isdigit() or not parts[1].isdigit():
        continue
    key = (int(parts[0]), int(parts[1]))
    if key in records:
        raise SystemExit(f'Duplicate Tanzil verse record: {key}')
    records[key] = parts[2]
if len(records) != 6236:
    raise SystemExit(f'Expected 6,236 pinned Tanzil verses, found {len(records)}')

packages = json.loads(config_path.read_text(encoding='utf-8'))
entry = next((p for p in packages['packages'] if p['name'] == 'mushaf_text'), None)
if entry is None:
    raise SystemExit('mushaf_text package is not present in package_config.json')
root_uri = urlparse(entry['rootUri'])
package_root = Path(root_uri.path) if root_uri.scheme == 'file' else (config_path.parent / entry['rootUri']).resolve()
tsv_path = package_root / 'assets/mushaf/hafs.tsv'
if not tsv_path.is_file():
    raise SystemExit(f'Mushaf Hafs TSV not found: {tsv_path}')

def normalize(text: str) -> str:
    # Preserve hamza as a letter and preserve the miniature waw used in
    # Isra 17:7. Other vowel/stop marks have edition-specific Unicode forms.
    text = unicodedata.normalize('NFKD', text)
    output = []
    for char in text:
        codepoint = ord(char)
        if codepoint in (0x0654, 0x0655):
            output.append('ء')
            continue
        if codepoint == 0x06E5:
            output.append(char)
            continue
        if char == 'ـ' or char == 'ٓ' or char in '۞۩۝':
            continue
        if unicodedata.category(char) in ('Mn', 'Me', 'Cf'):
            continue
        if char == 'ى':
            char = 'ي'
        elif char == 'ٲ':
            char = 'ا'
        elif char == 'ک':
            char = 'ك'
        elif char == 'ہ':
            char = 'ه'
        output.append(char)
    # Canonicalize hamza-on-alif versus a separate hamza followed by alif.
    return ''.join(output).replace('اء', 'ءا').replace(' ', '').replace('\\t', '')

basmala = normalize(records[(1, 1)])
seen = set()
mismatches = []
rows = tsv_path.read_text(encoding='utf-8-sig').splitlines()
for line_number, line in enumerate(rows, 1):
    fields = line.split('\t')
    if len(fields) != 8:
        raise SystemExit(f'Invalid Mushaf TSV row {line_number}: expected 8 columns')
    _, surah_raw, ayah_raw, _, page_raw, _, _, mushaf_text = fields
    key = (int(surah_raw), int(ayah_raw))
    if key in seen:
        raise SystemExit(f'Duplicate Mushaf TSV verse: {key}')
    seen.add(key)
    if key not in records:
        mismatches.append(f'{key[0]}:{key[1]} missing from Tanzil')
        continue
    reference = normalize(records[key])
    if key[1] == 1 and key[0] not in (1, 9) and reference.startswith(basmala):
        reference = reference[len(basmala):]
    actual = normalize(mushaf_text)
    if reference != actual and len(mismatches) < 20:
        mismatches.append(f'{key[0]}:{key[1]} text differs (Mushaf page {page_raw})')

if len(seen) != 6236:
    raise SystemExit(f'Expected 6,236 Mushaf TSV verses, found {len(seen)}')
if mismatches:
    raise SystemExit('Uthmani text mismatches: ' + '; '.join(mismatches))
print('Verified all 6,236 Uthmani Hafs verse texts against the pinned Tanzil source.')
