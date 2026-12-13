from pathlib import Path

p = Path("lib/main.dart")
s = p.read_text(encoding="utf-8")
a = s.find("class TafsirReaderPage extends StatefulWidget {")
b = s.find("// ---------- المصحف ----------", a)
if a < 0 or b < 0:
    raise SystemExit("Tafsir page block markers not found")

new = r'''Uri shiaTafsirSourceUri({required int sourceIndex, required int surah, required int ayah}) {
  if (surah < 1 || surah > 114 || ayah < 1) {
    throw ArgumentError("Invalid Quran reference");
  }
  switch (sourceIndex) {
    case 0:
      return Uri.https("najafdesertlibrary.com", "/tafsir/mizan/$surah/$ayah");
    case 1:
      return Uri.https("www.quran.alkafeel.net", "/quran/$surah");
    case 2:
      return Uri.https("najafdesertlibrary.com", "/tafsir/safi/$surah/$ayah");
    default:
      throw ArgumentError.value(sourceIndex, "sourceIndex");
  }
}

class TafsirReaderPage extends StatefulWidget {
  const TafsirReaderPage({required this.surah, required this.ayah, super.key});
  final int surah;
  final int ayah;

  @override
  State<TafsirReaderPage> createState() => _TafsirReaderPageState();
}

class _TafsirReaderPageState extends State<TafsirReaderPage> {
  int selectedSource = 0;
  static const sources = ["الميزان", "الأمثل", "أهل البيت (روائي)"];

  String get title => switch (selectedSource) {
    0 => "تفسير الميزان — العلامة السيد محمد حسين الطباطبائي",
    1 => "التفسير الأمثل — الشيخ ناصر مكارم الشيرازي",
    _ => "التفسير الصافي — المولى محسن الفيض الكاشاني",
  };

  String get institution => selectedSource == 1
      ? "معهد القرآن الكريم في العتبة العباسية المقدسة"
      : "مكتبة صحراء النجف — تراث أهل البيت عليهم السلام";

  String get note => switch (selectedSource) {
    0 => "يفتح نص تفسير الميزان للآية المحددة مباشرةً من المكتبة الشيعية.",
    1 => "يفتح صفحة السورة في معهد القرآن الكريم بالعتبة العباسية. اختر الآية المطلوبة ثم اختر تفسير الأمثل أو تفسير جامع.",
    _ => "اعتمدنا تفسير الصافي بديلاً روائياً قريباً لمصادر أهل البيت عليهم السلام. يفتح نص الآية مباشرةً من المكتبة الشيعية.",
  };

  void openSource() {
    final uri = shiaTafsirSourceUri(
      sourceIndex: selectedSource, surah: widget.surah, ayah: widget.ayah);
    Navigator.of(context).push(MaterialPageRoute<void>(
      builder: (_) => OfficialRadioWebPage(title: sources[selectedSource], url: uri.toString()),
    ));
  }

  @override
  Widget build(BuildContext context) {
    final verse = quran.getVerse(widget.surah, widget.ayah);
    final surahName = quran.getSurahNameArabic(widget.surah);
    return Scaffold(
      appBar: AppBar(title: const Text("تفسير الآية"), centerTitle: true),
      body: SafeArea(child: Column(children: [
        Padding(
          padding: const EdgeInsets.all(14),
          child: Card(child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(children: [
              Text("سورة $surahName • الآية \${arabicDigits(widget.ayah)}",
                style: const TextStyle(fontWeight: FontWeight.w800)),
              const SizedBox(height: 8),
              Text("﴿$verse﴾", textAlign: TextAlign.center,
                style: const TextStyle(fontFamily: _kfgqpcFontFamily, fontSize: 21, height: 2)),
            ]),
          )),
        ),
        SizedBox(height: 48, child: ListView.separated(
          padding: const EdgeInsets.symmetric(horizontal: 12),
          scrollDirection: Axis.horizontal,
          itemCount: sources.length,
          separatorBuilder: (_, __) => const SizedBox(width: 7),
          itemBuilder: (context, index) => ChoiceChip(
            label: Text(sources[index]),
            selected: selectedSource == index,
            onSelected: (_) => setState(() => selectedSource = index),
          ),
        )),
        Expanded(child: ListView(padding: const EdgeInsets.all(14), children: [
          Card(child: Padding(padding: const EdgeInsets.all(18), child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Icon(Icons.menu_book_outlined, size: 34),
              const SizedBox(height: 12),
              Text(title, textAlign: TextAlign.center,
                style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 17)),
              const SizedBox(height: 8),
              Text(institution, textAlign: TextAlign.center),
              const SizedBox(height: 12),
              Text(note, textAlign: TextAlign.center, style: const TextStyle(height: 1.8)),
              const SizedBox(height: 14),
              FilledButton.icon(
                onPressed: openSource,
                icon: const Icon(Icons.open_in_browser),
                label: const Text("فتح التفسير من المصدر الشيعي"),
              ),
              const SizedBox(height: 8),
              const Text(
                "يتطلب عرض النص الأصلي اتصالاً بالإنترنت. لا ننسخ الكتب إلى التطبيق من دون إذن إعادة نشر واضح.",
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 11, height: 1.7),
              ),
            ],
          ))),
        ])),
      ])),
    );
  }
}

'''
p.write_text(s[:a] + new + s[b:], encoding="utf-8")

test = r'''import 'package:flutter_test/flutter_test.dart';
import 'package:sana_alayat/main.dart' as app;

void main() {
  test("tafsir links are restricted to approved Shia sources", () {
    expect(app.shiaTafsirSourceUri(sourceIndex: 0, surah: 2, ayah: 160).host,
      "najafdesertlibrary.com");
    expect(app.shiaTafsirSourceUri(sourceIndex: 1, surah: 2, ayah: 160).host,
      "www.quran.alkafeel.net");
    expect(app.shiaTafsirSourceUri(sourceIndex: 2, surah: 2, ayah: 160).host,
      "najafdesertlibrary.com");
    expect(app.shiaTafsirSourceUri(sourceIndex: 0, surah: 114, ayah: 6).path,
      "/tafsir/mizan/114/6");
    expect(() => app.shiaTafsirSourceUri(sourceIndex: 0, surah: 115, ayah: 1),
      throwsArgumentError);
  });
}
'''
Path("test/tafsir_page_test.dart").write_text(test, encoding="utf-8")

dp = Path("DATA_SOURCES.md")
data = dp.read_text(encoding="utf-8")
section = """
## التفاسير الشيعية — آلية الوصول في الإصدار الحالي

- الميزان: تُفتح صفحة الآية مباشرة من مكتبة صحراء النجف، وهي مكتبة متخصصة في تراث أهل البيت عليهم السلام: https://najafdesertlibrary.com/tafsir/mizan/{surah}/{ayah}
- الأمثل: تُفتح صفحة السورة من معهد القرآن الكريم التابع للعتبة العباسية المقدسة: https://www.quran.alkafeel.net/quran/{surah}. اختر الآية ثم مصدر تفسير الأمثل أو تفسير جامع داخل صفحة المعهد.
- أهل البيت (روائي): المصدر المعتمد في الواجهة هو التفسير الصافي للمولى محسن الفيض الكاشاني، وتُفتح صفحة الآية من مكتبة صحراء النجف: https://najafdesertlibrary.com/tafsir/safi/{surah}/{ayah}
- لا تُضمّن النصوص الكاملة داخل APK؛ تُعرض من المواقع الشيعية الأصلية عبر WebView، لذلك يتطلب فتح التفسير اتصالاً بالإنترنت. لا نعيد توزيع نصوص الكتب محلياً قبل ثبوت إذن إعادة النشر.
- المصادر المعتمدة لهذه الواجهة حصراً: najafdesertlibrary.com و www.quran.alkafeel.net. لا يُستخدم مستودع Furqan أو مواقع سلفية أو أجنبية أو إسرائيلية مصدراً للتفاسير.
- مكتبة صحراء النجف: https://najafdesertlibrary.com/about
- معهد القرآن الكريم في العتبة العباسية: https://www.quran.alkafeel.net — الموقع يذكر أن حقوق النشر محفوظة للمعهد؛ لذلك يُفتح المحتوى من مصدره ولا يُنسخ إلى أصول التطبيق.
"""
if "## التفاسير الشيعية — آلية الوصول في الإصدار الحالي" not in data:
    dp.write_text(data + section, encoding="utf-8")
print("Installed Shia-only tafsir routing, docs, and source-host test.")
