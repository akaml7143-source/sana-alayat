#!/usr/bin/env python3
"""Apply verified deep-audit repairs to the restored Sana Al-Ayat source."""
from pathlib import Path
import re

main = Path('lib/main.dart')
helper = Path('lib/quran_text_utils.dart')
pubspec = Path('pubspec.yaml')
docs = Path('DATA_SOURCES.md')
for p in (main, helper, pubspec, docs):
    if not p.is_file():
        raise SystemExit(f'Missing expected audit target: {p}')
s = main.read_text(encoding='utf-8')

# Firdaws: map each tile to the page named on its card. The prior patch skipped
# this because it checked whether a class existed, not whether routing was fixed.
old = '''                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => i == 1
                      ? const MakharijLettersPage()
                      : i == 4
                          ? const FirdawsInteractiveMapPage()
                          : FirdawsClassPage(classIndex: i))),'''
new = '''                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => switch (i) {
                    0 => const FirdawsClassPage(classIndex: 0),
                    1 => const MakharijLettersPage(),
                    2 => const FirdawsInteractiveMapPage(),
                    3 => const FirdawsClassPage(classIndex: 2),
                    4 => const FirdawsClassPage(classIndex: 3),
                    _ => const FirdawsClassPage(classIndex: 0),
                  })),'''
if s.count(old) != 1:
    raise SystemExit('Firdaws stale route block not found exactly once')
s = s.replace(old, new, 1)

# Remove redundant import: MediaItem is re-exported by just_audio_background.
s, n = re.subn(r"(?m)^import 'package:audio_service/audio_service\.dart' show MediaItem;\n", '', s)
if n != 1:
    raise SystemExit(f'Expected one redundant audio_service import, found {n}')

# Sanitize persistent Khatma completion data so damaged preferences cannot crash startup.
old = "  done.value = (prefs.getStringList('done') ?? []).map(int.parse).toSet();"
new = '''  done.value = (prefs.getStringList('done') ?? const <String>[])
      .map(int.tryParse)
      .whereType<int>()
      .where((page) => page >= 1 && page <= totalPages)
      .toSet();'''
if s.count(old) != 1:
    raise SystemExit('Khatma saved-page parsing anchor not found')
s = s.replace(old, new, 1)

# Ignore malformed/out-of-range saved bookmarks.
old = "    final marks = prefs.getStringList('marks') ?? [];"
new = '''    final marks = (prefs.getStringList('marks') ?? const <String>[])
        .map(int.tryParse)
        .whereType<int>()
        .where((page) => page >= 1 && page <= totalPages)
        .toSet()
        .toList()
      ..sort();'''
if s.count(old) != 2:
    raise SystemExit(f'Expected two bookmark reads, found {s.count(old)}')
s = s.replace(old, new, 1)
old = '''            for (final m in marks)
              ListTile(
                leading: const Icon(Icons.bookmark, color: gold),
                title: Text('صفحة $m'),
                onTap: () {
                  Navigator.pop(context);
                  open(int.parse(m));
                },
              ),'''
new = '''            for (final pageNumber in marks)
              ListTile(
                leading: const Icon(Icons.bookmark, color: gold),
                title: Text('صفحة ${arabicDigits(pageNumber)}'),
                onTap: () {
                  Navigator.pop(context);
                  open(pageNumber);
                },
              ),'''
if s.count(old) != 1:
    raise SystemExit('Bookmark render/open block not found')
s = s.replace(old, new, 1)

# Only report a completed Khatma after all 604 pages have been marked.
old = '''    if (completedPage >= totalPages) {
      if (done.value.length >= totalPages) recordCompletedKhatma();
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('اكتملت الختمة، تقبل الله منك')),
      );
      return;
    }'''
new = '''    if (completedPage >= totalPages) {
      final isKhatmaComplete = done.value.length >= totalPages;
      if (isKhatmaComplete) recordCompletedKhatma();
      final message = isKhatmaComplete
          ? 'اكتملت الختمة، تقبل الله منك'
          : 'وصلت إلى نهاية المصحف، وبقي ${arabicDigits(totalPages - done.value.length)} صفحة غير مسجلة ضمن الختمة';
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
      return;
    }'''
if s.count(old) != 1:
    raise SystemExit('Khatma completion message block not found')
s = s.replace(old, new, 1)

# Catch asynchronous playback failures as well as source-loading failures.
old = '''      if (mounted) setState(() => _loading = false);
      unawaited(quranRadioPlayer.play());
    } catch (_) {'''
new = '''      if (mounted) setState(() => _loading = false);
      unawaited(_playSafely());
    } catch (_) {'''
if s.count(old) != 1:
    raise SystemExit('Radio initial play call not found')
s = s.replace(old, new, 1)
old = '''  Future<void> _togglePlayback() async {
    if (quranRadioPlayer.playing) {
      await quranRadioPlayer.pause();
      return;
    }'''
new = '''  Future<void> _playSafely() async {
    try {
      await quranRadioPlayer.play();
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _error = 'تعذّر تشغيل البث حالياً. جرّب الإذاعة الأخرى أو تحقق من الاتصال.';
      });
    }
  }

  Future<void> _togglePlayback() async {
    if (quranRadioPlayer.playing) {
      try {
        await quranRadioPlayer.pause();
      } catch (_) {
        if (mounted) setState(() => _error = 'تعذّر إيقاف البث حالياً.');
      }
      return;
    }'''
if s.count(old) != 1:
    raise SystemExit('Radio toggle anchor not found')
s = s.replace(old, new, 1)
s, n = re.subn(r'unawaited\(quranRadioPlayer\.play\(\)\);', 'unawaited(_playSafely());', s)
if n != 1:
    raise SystemExit(f'Expected one radio resume call, found {n}')
main.write_text(s, encoding='utf-8')

# Search strips Quranic marks and normalizes common alif variants. This changes
# search matching only; it never modifies displayed or copied Quran text.
helper.write_text(r'''/// Normalizes Arabic spelling marks for search only.
/// Displayed Quran text is never changed by this helper.
String removeArabicDiacritics(String value) => value
    .replaceAll('وٰ', 'ا')
    .replaceAll('ىٰ', 'ى')
    .replaceAll('ٰ', 'ا')
    .replaceAll(RegExp(r'[\u064B-\u065F\u06D6-\u06ED\u0640]'), '')
    .replaceAll(RegExp(r'[۞۩۝ء]'), '')
    .replaceAll(RegExp(r'[أإآٱٲ]'), 'ا')
    .replaceAll(RegExp(r'[ىئ]'), 'ي')
    .replaceAll('ؤ', 'و')
    .replaceAll('ک', 'ك')
    .replaceAll('ہ', 'ه');
''', encoding='utf-8')

# Pin the Quran lookup dataset and remove the unnecessary direct audio_service dep.
yaml = pubspec.read_text(encoding='utf-8')
yaml, n = re.subn(r'(?m)^  audio_service:\s*\^0\.18\.19\s*\n', '', yaml)
if n != 1:
    raise SystemExit(f'Expected one audio_service dependency, found {n}')
yaml, n = re.subn(r'(?m)^  quran:\s*\^1\.4\.1\s*$', '  quran: 1.4.1', yaml)
if n != 1:
    raise SystemExit(f'Expected one quran dependency to pin, found {n}')
pubspec.write_text(yaml, encoding='utf-8')

# Cross-check the text and page-number mapping of both offline Quran sources.
test = Path('test/quran_data_consistency_test.dart')
test.parent.mkdir(parents=True, exist_ok=True)
test.write_text(r'''import 'package:flutter_test/flutter_test.dart';
import 'package:mushaf_text/mushaf_text.dart' as mushaf;
import 'package:quran/quran.dart' as quran_api;
import 'package:sana_alayat/quran_text_utils.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('all 6,236 Mushaf verse IDs and Madani page mappings agree', () async {
    final ayahs = await mushaf.Quran.ayahs();
    expect(ayahs.length, 6236);
    expect(quran_api.totalVerseCount, 6236);
    final pageMismatches = <String>[];
    final seen = <String>{};

    for (final ayah in ayahs) {
      final id = '${ayah.surah}:${ayah.number}';
      expect(seen.add(id), isTrue, reason: 'Duplicate Mushaf ayah $id');
      expect(ayah.text.trim(), isNotEmpty, reason: 'Empty Mushaf ayah $id');
      expect(
        quran_api.getVerse(ayah.surah, ayah.number).trim(),
        isNotEmpty,
        reason: 'Empty lookup ayah $id',
      );
      final appPage = quran_api.getPageNumber(ayah.surah, ayah.number);
      if (appPage != ayah.page && pageMismatches.length < 20) {
        pageMismatches.add('$id (مصحف ${ayah.page}، فهرس $appPage)');
      }
    }

    expect(seen.length, 6236);
    expect(pageMismatches, isEmpty, reason: 'اختلاف الصفحات: $pageMismatches');
  });

  test('search normalization handles common Uthmani forms', () {
    expect(removeArabicDiacritics('ٱلْحَمْدُ لِلَّهِ'), 'الحمد لله');
    expect(removeArabicDiacritics('إِيَّاكَ نَعْبُدُ'), 'اياك نعبد');
    expect(removeArabicDiacritics('الْقُرْآنُ'), 'القران');
    expect(removeArabicDiacritics('ٱلْعَٰلَمِينَ'), 'العالمين');
    expect(removeArabicDiacritics('ٱلصَّلَوٰةَ'), 'الصلاة');
  });
}
''', encoding='utf-8')

# Correct the data-source note (the lookup and printed Mushaf are distinct datasets).
doc = docs.read_text(encoding='utf-8')
old = '- Verse search and lookup use the same bundled KFGQPC Hafs data; no duplicate generated JSON or 604 page images are packaged.'
new = '- Verse search and general lookup use the pinned `quran` 1.4.1 dataset (Tanzil simple script); the printed-page renderer uses KFGQPC Hafs text from `mushaf_text`. CI compares all 6,236 printed Uthmani verses to the pinned Tanzil Uthmani reference, and separately verifies every Madani page index against the lookup package.'
if doc.count(old) != 1:
    raise SystemExit('Outdated Quran data-source note not found')
docs.write_text(doc.replace(old, new, 1), encoding='utf-8')

// Verify the printed Uthmani data against the workflow's pinned Tanzil Hafs text.
const verifier = Path('scripts/verify_uthmani_mushaf_source.py');
verifier.write_text(r'''#!/usr/bin/env python3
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
    # The miniature waw in this orthography is a notation sign, not an extra
    # consonant in the simplified comparison form.
    text = text.replace('ۥ', '')
    text = unicodedata.normalize('NFKD', text)
    output = []
    for char in text:
        if char == 'ـ' or char in '۞۩۝ء':
            continue
        if unicodedata.category(char) in ('Mn', 'Me', 'Cf'):
            continue
        if char in 'ٱأإآٲ':
            char = 'ا'
        elif char in 'ىيئی':
            char = 'ي'
        elif char == 'ک':
            char = 'ك'
        elif char == 'ہ':
            char = 'ه'
        output.append(char)
    return ''.join(output).replace(' ', '').replace('\t', '')

basmala = normalize(records[(1, 1)])
seen = set()
mismatches = []
for line_number, line in enumerate(tsv_path.read_text(encoding='utf-8-sig').splitlines(), 1):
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
''', encoding='utf-8')

print('Applied deep-audit fixes: Firdaws routing, Khatma completion status, safe saved-page data, radio error handling, Arabic search normalization, and cross-dataset Quran tests.')
