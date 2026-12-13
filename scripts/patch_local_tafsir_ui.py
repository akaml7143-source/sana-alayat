from pathlib import Path

main_path = Path("lib/main.dart")
source = main_path.read_text(encoding="utf-8")

def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(label + ": expected one anchor, found " + str(count))
    return text.replace(old, new, 1)

# Remove the old download-first PDF catalogue and retain the Arabic normalizer.
start = source.index("/// Offline tafsir catalog.")
end = source.index("class EmbeddedTafsirPassage", start)
normalizer = """String normalizeTafsirSearchText(String value) {
  return value
      .replaceAll('ـ', '')
      .replaceAll(RegExp(r'[\\\\u064B-\\\\u065F\\\\u0670\\\\u06D6-\\\\u06ED]'), '')
      .replaceAll(RegExp(r'[أإآٱ]'), 'ا')
      .replaceAll('ى', 'ي')
      .replaceAll('ؤ', 'و')
      .replaceAll('ئ', 'ي')
      .replaceAll(RegExp(r'[^\\\\u0621-\\\\u063A\\\\u0641-\\\\u064A\\\\s]'), ' ')
      .replaceAll(RegExp(r'\\\\s+'), ' ')
      .trim();
}

"""
source = source[:start] + normalizer + source[end:]

# Add the local SQLite dependency import.
import_anchor = "import 'package:shared_preferences/shared_preferences.dart';\n"
if "import 'package:sqflite/sqflite.dart';" not in source:
    source = replace_once(
        source, import_anchor,
        import_anchor + "import 'package:sqflite/sqflite.dart';\n",
        "sqflite import",
    )

store_anchor = "class _EmbeddedTafsirAyahPanel extends StatelessWidget {"
store_code = r'''
class LocalArabicTafsirBook {
  const LocalArabicTafsirBook({
    required this.id,
    required this.title,
    required this.author,
    required this.asset,
    required this.fileName,
    required this.expectedBytes,
    required this.contentColumn,
    this.note = '',
  });

  final String id;
  final String title;
  final String author;
  final String asset;
  final String fileName;
  final int expectedBytes;
  final String contentColumn;
  final String note;
}

class LocalArabicTafsirPassage {
  const LocalArabicTafsirPassage({
    required this.book,
    required this.contentId,
    required this.text,
  });
  final LocalArabicTafsirBook book;
  final int contentId;
  final String text;
}

class LocalArabicTafsirDatabase {
  LocalArabicTafsirDatabase._();

  static const Map<String, LocalArabicTafsirBook> books = {
    'almizan': LocalArabicTafsirBook(
      id: 'almizan',
      title: 'تفسير الميزان',
      author: 'العلامة السيد محمد حسين الطباطبائي',
      asset: 'assets/tafsir/sqlite/almizan_ar.db',
      fileName: 'sana_almizan_ar.db',
      expectedBytes: 26828800,
      contentColumn: 'content',
    ),
    'amthal': LocalArabicTafsirBook(
      id: 'amthal',
      title: 'تفسير الأمثل',
      author: 'آية الله العظمى ناصر مكارم الشيرازي وفريقه العلمي',
      asset: 'assets/tafsir/sqlite/amthal_ar.db',
      fileName: 'sana_amthal_ar.db',
      expectedBytes: 113025024,
      contentColumn: 'content_ar',
      note: 'النص العربي المتاح في قاعدة البيانات مصدره الحقل content_ar الموصوف في مستودع البيانات بأنه مولّد باستخدام الذكاء الاصطناعي؛ لا يُقدّم على أنه طبعة عربية رسمية محققة.',
    ),
    'safi': LocalArabicTafsirBook(
      id: 'safi',
      title: 'التفسير الصافي',
      author: 'المولى محسن الفيض الكاشاني',
      asset: 'assets/tafsir/sqlite/safi_ar.db',
      fileName: 'sana_safi_ar.db',
      expectedBytes: 32714752,
      contentColumn: 'content',
    ),
  };

  static final Map<String, Future<Database>> _databaseFutures = {};

  static Future<Database> _open(LocalArabicTafsirBook book) =>
      _databaseFutures.putIfAbsent(book.id, () => _openImpl(book));

  static Future<Database> _openImpl(LocalArabicTafsirBook book) async {
    final directoryPath = await getDatabasesPath();
    await Directory(directoryPath).create(recursive: true);
    final target = File(directoryPath + '/' + book.fileName);
    if (!await target.exists() || await target.length() != book.expectedBytes) {
      final data = await rootBundle.load(book.asset);
      final bytes = data.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes);
      if (bytes.lengthInBytes != book.expectedBytes) {
        throw StateError(
          'حجم قاعدة ' + book.title + ' غير مطابق للمصدر: ' +
          bytes.lengthInBytes.toString(),
        );
      }
      final temporary = File(target.path + '.part');
      if (await temporary.exists()) await temporary.delete();
      await temporary.writeAsBytes(bytes, flush: true);
      if (await target.exists()) await target.delete();
      await temporary.rename(target.path);
    }
    return openDatabase(target.path, readOnly: true, singleInstance: true);
  }

  static Future<List<LocalArabicTafsirPassage>> forAyah(
    int surah,
    int ayah,
  ) async {
    final passages = <LocalArabicTafsirPassage>[];
    for (final book in books.values) {
      final database = await _open(book);
      final sql = 'SELECT c.content_id AS content_id, c.' +
          book.contentColumn +
          ' AS tafsir_text FROM ayah_mapping m '
          'INNER JOIN content c ON c.content_id = m.content_id '
          'WHERE m.surah_number = ? AND m.ayah_number = ?';
      final rows = await database.rawQuery(sql, [surah, ayah]);
      final seen = <int>{};
      for (final row in rows) {
        final id = row['content_id'] as int?;
        final text = (row['tafsir_text'] as String?)?.trim() ?? '';
        if (id == null || text.isEmpty || !seen.add(id)) continue;
        passages.add(LocalArabicTafsirPassage(
          book: book,
          contentId: id,
          text: text,
        ));
      }
    }
    return passages;
  }

  static Future<List<Map<String, Object?>>> bookSections(
    String bookId, {
    String query = '',
    required int offset,
    int limit = 24,
  }) async {
    final book = books[bookId];
    if (book == null) throw ArgumentError.value(bookId, 'bookId');
    final database = await _open(book);
    final column = book.contentColumn;
    if (query.trim().isEmpty) {
      return database.rawQuery(
        'SELECT content_id, ' + column +
            ' AS tafsir_text FROM content ORDER BY content_id LIMIT ? OFFSET ?',
        [limit, offset],
      );
    }
    return database.rawQuery(
      'SELECT content_id, ' + column +
          ' AS tafsir_text FROM content WHERE ' + column +
          ' LIKE ? ORDER BY content_id LIMIT ? OFFSET ?',
      ['%' + query.trim() + '%', limit, offset],
    );
  }

  static Future<String> loadLicense() async {
    final databaseLicense = await rootBundle.loadString(
      'assets/tafsir/sqlite/SOURCES_AND_LICENSES.txt',
    );
    final openItiLicense = await rootBundle.loadString(
      'assets/tafsir/openiti/SOURCES_AND_LICENSES.txt',
    );
    return databaseLicense + '\n\n' + openItiLicense;
  }
}

class _LocalArabicTafsirAyahPanel extends StatelessWidget {
  const _LocalArabicTafsirAyahPanel({required this.surah, required this.ayah});
  final int surah;
  final int ayah;

  @override
  Widget build(BuildContext context) =>
      FutureBuilder<List<LocalArabicTafsirPassage>>(
        future: LocalArabicTafsirDatabase.forAyah(surah, ayah),
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Card(
              child: Padding(
                padding: EdgeInsets.all(16),
                child: Center(child: CircularProgressIndicator()),
              ),
            );
          }
          if (snapshot.hasError) {
            return Card(
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Text(
                  'تعذّر فتح مكتبة التفاسير المضمّنة: ' + snapshot.error.toString(),
                  style: const TextStyle(height: 1.7),
                ),
              ),
            );
          }
          final passages = snapshot.data ?? const <LocalArabicTafsirPassage>[];
          return Card(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const Text(
                    'التفاسير العربية الكاملة المضمّنة',
                    style: TextStyle(fontWeight: FontWeight.w900, fontSize: 16),
                  ),
                  const SizedBox(height: 5),
                  const Text(
                    'الميزان والأمثل والصافي محفوظة داخل التطبيق، وتُفتح دون تنزيل أو اتصال بالإنترنت.',
                    style: TextStyle(height: 1.6, fontSize: 12),
                  ),
                  const SizedBox(height: 8),
                  if (passages.isEmpty)
                    const Text('لا يوجد نص مفهرس لهذه الآية في قواعد البيانات الحالية.')
                  else
                    for (final passage in passages)
                      ExpansionTile(
                        tilePadding: EdgeInsets.zero,
                        title: Text(
                          passage.book.title,
                          style: const TextStyle(fontWeight: FontWeight.w900),
                        ),
                        subtitle: Text(
                          passage.book.note.isEmpty
                              ? passage.book.author
                              : passage.book.author + '\\n' + passage.book.note,
                        ),
                        children: [
                          SelectableText(
                            passage.text,
                            textAlign: TextAlign.start,
                            style: const TextStyle(height: 1.9, fontSize: 15),
                          ),
                          const SizedBox(height: 8),
                          Text(
                            'المادة محفوظة محلياً داخل التطبيق • رقم المقطع ' +
                                arabicDigits(passage.contentId),
                            style: TextStyle(
                              fontSize: 11,
                              color: Theme.of(context).colorScheme.secondary,
                            ),
                          ),
                        ],
                      ),
                  const SizedBox(height: 4),
                  OutlinedButton.icon(
                    onPressed: () => Navigator.of(context).push(
                      MaterialPageRoute<void>(
                        builder: (_) => const EmbeddedShiaTafsirLibraryPage(),
                      ),
                    ),
                    icon: const Icon(Icons.library_books_outlined),
                    label: const Text('فتح مكتبة التفاسير الكاملة'),
                  ),
                ],
              ),
            ),
          );
        },
      );
}

class LocalArabicTafsirBookPage extends StatefulWidget {
  const LocalArabicTafsirBookPage({required this.bookId, super.key});
  final String bookId;

  @override
  State<LocalArabicTafsirBookPage> createState() =>
      _LocalArabicTafsirBookPageState();
}

class _LocalArabicTafsirBookPageState extends State<LocalArabicTafsirBookPage> {
  final TextEditingController _search = TextEditingController();
  final List<Map<String, Object?>> _sections = [];
  bool _loading = false;
  bool _hasMore = true;
  String _query = '';
  int _offset = 0;
  static const int _pageSize = 24;

  LocalArabicTafsirBook get _book =>
      LocalArabicTafsirDatabase.books[widget.bookId]!;

  @override
  void initState() {
    super.initState();
    _loadSections(reset: true);
  }

  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  Future<void> _loadSections({bool reset = false}) async {
    if (_loading || (!reset && !_hasMore)) return;
    if (reset) {
      setState(() {
        _query = _search.text.trim();
        _offset = 0;
        _sections.clear();
        _hasMore = true;
      });
    }
    setState(() => _loading = true);
    try {
      final rows = await LocalArabicTafsirDatabase.bookSections(
        widget.bookId,
        query: _query,
        offset: _offset,
        limit: _pageSize,
      );
      if (!mounted) return;
      setState(() {
        _sections.addAll(rows);
        _offset += rows.length;
        _hasMore = rows.length == _pageSize;
        _loading = false;
      });
    } catch (error) {
      if (!mounted) return;
      setState(() => _loading = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('تعذّر تحميل فقرات التفسير: ' + error.toString())),
      );
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: Text(_book.title)),
        body: Column(
          children: [
            if (_book.note.isNotEmpty)
              Padding(
                padding: const EdgeInsets.fromLTRB(12, 8, 12, 0),
                child: Text(_book.note, style: const TextStyle(fontSize: 11, height: 1.6)),
              ),
            Padding(
              padding: const EdgeInsets.all(12),
              child: TextField(
                controller: _search,
                textInputAction: TextInputAction.search,
                onSubmitted: (_) => _loadSections(reset: true),
                decoration: InputDecoration(
                  hintText: 'ابحث داخل التفسير',
                  prefixIcon: const Icon(Icons.search),
                  suffixIcon: IconButton(
                    onPressed: () {
                      _search.clear();
                      _loadSections(reset: true);
                    },
                    icon: const Icon(Icons.clear),
                  ),
                  border: const OutlineInputBorder(),
                ),
              ),
            ),
            Expanded(
              child: ListView.builder(
                padding: const EdgeInsets.fromLTRB(12, 4, 12, 16),
                itemCount: _sections.length + (_hasMore ? 1 : 0),
                itemBuilder: (context, index) {
                  if (index == _sections.length) {
                    return Padding(
                      padding: const EdgeInsets.all(12),
                      child: Center(
                        child: _loading
                            ? const CircularProgressIndicator()
                            : OutlinedButton(
                                onPressed: _loadSections,
                                child: const Text('تحميل المزيد من فقرات الكتاب'),
                              ),
                      ),
                    );
                  }
                  final row = _sections[index];
                  final id = row['content_id'] as int? ?? index + 1;
                  final body = (row['tafsir_text'] as String?) ?? '';
                  return Card(
                    child: ExpansionTile(
                      title: Text('المقطع ' + arabicDigits(id)),
                      childrenPadding: const EdgeInsets.fromLTRB(14, 0, 14, 14),
                      children: [
                        SelectableText(body, style: const TextStyle(height: 1.9, fontSize: 15)),
                      ],
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      );
}

'''
source = replace_once(source, store_anchor, store_code + store_anchor, "insert SQLite tafsir reader")

# Show complete Arabic SQLite books at the start of the local library.
library_anchor = "            for (final entry in EmbeddedShiaTafsirStore.books.entries)\n"
insert = """            for (final entry in LocalArabicTafsirDatabase.books.entries)
              Card(
                child: ListTile(
                  leading: const Icon(Icons.menu_book_rounded),
                  title: Text(entry.value.title,
                    style: const TextStyle(fontWeight: FontWeight.w900)),
                  subtitle: Text(entry.value.author + '\\nمضمن بالكامل داخل التطبيق • لا يحتاج إلى تنزيل'),
                  isThreeLine: true,
                  trailing: const Icon(Icons.chevron_left),
                  onTap: () => Navigator.of(context).push(
                    MaterialPageRoute<void>(
                      builder: (_) => LocalArabicTafsirBookPage(bookId: entry.key),
                    ),
                  ),
                ),
              ),
"""
source = replace_once(source, library_anchor, insert + library_anchor, "add SQLite books to library")

# Rename old OpenITI passage card, then wrap it with the full SQLite books panel.
source = replace_once(
    source,
    "class _EmbeddedTafsirAyahPanel extends StatelessWidget {",
    "class _OpenItiTafsirAyahPanel extends StatelessWidget {",
    "rename supplementary OpenITI ayah panel",
)
source = replace_once(
    source,
    "  const _EmbeddedTafsirAyahPanel({required this.surah, required this.ayah});",
    "  const _OpenItiTafsirAyahPanel({required this.surah, required this.ayah});",
    "rename supplementary OpenITI panel constructor",
)

wrapper_anchor = "class EmbeddedShiaTafsirLibraryPage extends StatelessWidget {"
wrapper = """class _EmbeddedTafsirAyahPanel extends StatelessWidget {
  const _EmbeddedTafsirAyahPanel({required this.surah, required this.ayah});
  final int surah;
  final int ayah;

  @override
  Widget build(BuildContext context) => Column(
        children: [
          _LocalArabicTafsirAyahPanel(surah: surah, ayah: ayah),
          _OpenItiTafsirAyahPanel(surah: surah, ayah: ayah),
        ],
      );
}

"""
source = replace_once(source, wrapper_anchor, wrapper + wrapper_anchor, "wrap SQLite and OpenITI panels")

# Combine both source licences in the in-app licence page.
old_license = """  static Future<String> loadLicense() =>
      rootBundle.loadString('assets/tafsir/openiti/SOURCES_AND_LICENSES.txt');
"""
new_license = """  static Future<String> loadLicense() async {
    final databaseLicense = await rootBundle.loadString(
      'assets/tafsir/sqlite/SOURCES_AND_LICENSES.txt',
    );
    final openItiLicense = await rootBundle.loadString(
      'assets/tafsir/openiti/SOURCES_AND_LICENSES.txt',
    );
    return databaseLicense + '\\n\\n' + openItiLicense;
  }
"""
source = replace_once(source, old_license, new_license, "combine tafsir licences")

# Replace PDF-download UI and the PDF viewer with a local-only tafsir reader.
reader_start = source.index("class TafsirReaderPage extends StatefulWidget {")
reader_end = source.index("// ---------- المصحف ----------", reader_start)
reader_code = """class TafsirReaderPage extends StatelessWidget {
  const TafsirReaderPage({
    required this.surah,
    required this.ayah,
    super.key,
  });

  final int surah;
  final int ayah;

  @override
  Widget build(BuildContext context) {
    final verse = quran.getVerse(surah, ayah);
    final surahName = quran.getSurahNameArabic(surah);
    return Scaffold(
      appBar: AppBar(title: const Text('تفسير الآية'), centerTitle: true),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(14, 10, 14, 24),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                children: [
                  Text(
                    'سورة ' + surahName + ' • الآية ' + arabicDigits(ayah),
                    style: const TextStyle(fontWeight: FontWeight.w800),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    '﴿' + verse + '﴾',
                    textAlign: TextAlign.center,
                    style: const TextStyle(
                      fontFamily: _appFontFamily,
                      fontSize: 21,
                      height: 2,
                    ),
                  ),
                ],
              ),
            ),
          ),
          _EmbeddedTafsirAyahPanel(surah: surah, ayah: ayah),
          Card(
            child: ListTile(
              leading: const Icon(Icons.library_books_outlined),
              title: const Text('مكتبة التفاسير الشيعية الكاملة'),
              subtitle: const Text('الكتب محفوظة داخل التطبيق وتعمل دون تنزيل شبكي.'),
              trailing: const Icon(Icons.chevron_left),
              onTap: () => Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => const EmbeddedShiaTafsirLibraryPage(),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

"""
source = source[:reader_start] + reader_code + source[reader_end:]

# Remove PDFium setup and import now that no user-facing PDF downloader exists.
source = source.replace("import 'package:pdfrx/pdfrx.dart';\n", "")
source = source.replace("  await pdfrxFlutterInitialize();\n", "")

# Fix the exact invalid const identified in build #394.
source = replace_once(
    source,
    "          const Text(\n            'كل الإذاعات مدرجة هنا",
    "          Text(\\n            'كل الإذاعات مدرجة هنا",
    "fix dynamic colour in radio player footer",
)

main_path.write_text(source, encoding="utf-8")

# Drop the dependency that only powered the now-removed manual PDF reader.
pubspec_path = Path("pubspec.yaml")
pubspec = pubspec_path.read_text(encoding="utf-8")
pubspec = pubspec.replace("  pdfrx: 2.6.5\n", "")
pubspec_path.write_text(pubspec, encoding="utf-8")

# Replace the former download-catalog test suite with the offline SQLite contract.
Path("test/tafsir_page_test.dart").write_text(
    """import 'package:flutter_test/flutter_test.dart';
import 'package:sana_alayat/main.dart' as app;

void main() {
  test('the complete Arabic Shia tafsir databases are bundled locally', () {
    expect(
      app.LocalArabicTafsirDatabase.books.keys.toList(),
      ['almizan', 'amthal', 'safi'],
    );
    expect(
      app.LocalArabicTafsirDatabase.books.values
          .map((book) => book.expectedBytes).toList(),
      [26828800, 113025024, 32714752],
    );
  });

  test('the Arabic Amthal source field is identified transparently', () {
    final book = app.LocalArabicTafsirDatabase.books['amthal']!;
    expect(book.contentColumn, 'content_ar');
    expect(book.note, contains('الذكاء الاصطناعي'));
  });

  test('SQLite tafsir assets are embedded and sized', () {
    for (final book in app.LocalArabicTafsirDatabase.books.values) {
      expect(book.asset, startsWith('assets/tafsir/sqlite/'));
      expect(book.fileName, startsWith('sana_'));
      expect(book.expectedBytes, greaterThan(1024 * 1024));
    }
  });

  test('Arabic tafsir search normalization removes diacritics', () {
    expect(
      app.normalizeTafsirSearchText('بِسْمِ ٱللَّٰهِ الرَّحْمَٰنِ'),
      'بسم الله الرحمن',
    );
  });
}
""",
    encoding="utf-8",
)

# Use package imports in the OpenITI tests rather than relative lib paths.
embedded_test = Path("test/embedded_tafsir_test.dart")
if embedded_test.exists():
    embedded = embedded_test.read_text(encoding="utf-8")
    embedded = embedded.replace(
        "import '../lib/main.dart' as app;",
        "import 'package:sana_alayat/main.dart' as app;",
    )
    embedded = embedded.replace(
        "import '../lib/main.dart';",
        "import 'package:sana_alayat/main.dart';",
    )
    embedded_test.write_text(embedded, encoding="utf-8")

print("Installed local Arabic Mizan, Amthal, and Safi SQLite reader; removed manual PDF-download UI and PDFium dependency.")
