#!/usr/bin/env python3
"""Restore the omitted miniature-waw and maddah signs in Isra 17:7."""
from pathlib import Path
from urllib.parse import unquote, urlparse
import json

config_path = Path('.dart_tool/package_config.json')
if not config_path.is_file():
    raise SystemExit('Dart package configuration is missing')
config = json.loads(config_path.read_text(encoding='utf-8'))
entry = next((p for p in config.get('packages', []) if p.get('name') == 'mushaf_text'), None)
if entry is None:
    raise SystemExit('Pinned mushaf_text package is not resolved')
uri = urlparse(entry['rootUri'])
package_root = Path(unquote(uri.path)) if uri.scheme == 'file' else (config_path.parent / unquote(entry['rootUri'])).resolve()
tsv = package_root / 'assets/mushaf/hafs.tsv'
if not tsv.is_file():
    raise SystemExit('mushaf_text Hafs TSV is missing')

lines = tsv.read_text(encoding='utf-8-sig').splitlines()
matches = 0
old = 'لِيَسُـُٔواْ'
new = 'لِيَسُـۥٓـُٔوا۟'
for index, line in enumerate(lines):
    fields = line.split('\t')
    if len(fields) != 8 or fields[1] != '17' or fields[2] != '7':
        continue
    old_count = fields[7].count(old)
    new_count = fields[7].count(new)
    if old_count == 1 and new_count == 0:
        fields[7] = fields[7].replace(old, new, 1)
        lines[index] = '\t'.join(fields)
        matches += 1
    elif old_count == 0 and new_count == 1:
        # Pub cache can retain a correctly patched TSV between builds.
        # Accept this idempotent state rather than treating it as corruption.
        matches += 1
    else:
        raise SystemExit('Unexpected Isra 17:7 orthography; refusing to patch blindly')
if matches != 1:
    raise SystemExit(f'Expected one Isra 17:7 record, found {matches}')
tsv.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('Restored the printed Mushaf miniature-waw/maddah notation in Isra 17:7.')
