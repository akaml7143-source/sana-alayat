#!/usr/bin/env python3
"""Remove every embedded tafsir component and install the offline recitation engine."""
from pathlib import Path
import re
import shutil

root = Path.cwd()

# The build archive restores the previous network-key tracker. Replace it with
# the reviewed fully local page before dependency checks or Flutter analysis.
offline_page = root / "source/recitation_tracking_page_offline.dart"
app_page = root / "lib/recitation_tracking_page.dart"
if not offline_page.is_file():
    raise SystemExit("Offline recitation page source is missing")
shutil.copy2(offline_page, app_page)

# Flutter analyze recursively scans every Dart file in the package, including
# tooling/source folders. Remove temporary copies after installing the app copy.
offline_page.unlink()
for temporary_dart in (
    root / "scripts/recitation_tracking_page.dart",
    root / "scripts/recitation_tracking_page_test.dart",
):
    if temporary_dart.exists():
        temporary_dart.unlink()

main_path = root / "lib/main.dart"
main = main_path.read_text(encoding="utf-8")

# Remove the complete tafsir and inline-word-meaning module.
start_marker = "// ---------- التفسير ومعاني الكلمات ----------"
end_marker = "// ---------- المصحف ----------"
start = main.find(start_marker)
end = main.find(end_marker, start + 1) if start >= 0 else -1
if start >= 0:
    if end < 0:
        raise SystemExit("Could not find the end of the tafsir module")
    main = main[:start] + main[end:]

# Remove the old inline meanings / tafsir actions from the ayah long-press sheet.
select_start = main.find("  Future<void> select(int s, int v) async {")
if select_start < 0:
    raise SystemExit("Could not find the ayah action sheet")
builder_start = main.find("      builder: (sheetContext) {", select_start)
builder_end = main.find("\n      },\n    );", builder_start) if builder_start >= 0 else -1
if builder_start < 0 or builder_end < 0:
    raise SystemExit("Could not isolate the ayah action sheet builder")
new_builder = """      builder: (sheetContext) => SafeArea(
        child: Padding(
          padding: EdgeInsets.fromLTRB(
            16,
            4,
            16,
            16 + MediaQuery.of(sheetContext).viewInsets.bottom,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              ListTile(
                leading: const Icon(Icons.copy),
                title: const Text('نسخ الآية'),
                onTap: () async {
                  await Clipboard.setData(ClipboardData(text: text));
                  if (sheetContext.mounted) Navigator.pop(sheetContext);
                },
              ),
              ListTile(
                leading: const Icon(Icons.share),
                title: const Text('مشاركة'),
                onTap: () async {
                  Navigator.pop(sheetContext);
                  await SharePlus.instance.share(ShareParams(text: text));
                },
              ),
              ListTile(
                leading: const Icon(Icons.headphones_rounded),
                title: const Text('استماع الآية'),
                subtitle: const Text('محمود خليل الحصري • حفص عن عاصم'),
                onTap: () {
                  Navigator.pop(sheetContext);
                  unawaited(_playSingleAyah(s, v));
                },
              ),
            ],
          ),
        ),
      ),"""
main = main[:builder_start] + new_builder + main[builder_end + len("\n      },"):]
main = main.replace("import 'package:sqflite/sqflite.dart';\n", "")
main = main.replace("سؤال بلا نص أو تفسير:", "سؤال بلا نص أو شرح:")
# Replace template quiz tests with one stable interaction test. The test scrolls
# the chosen answer and the progression action into view before tapping.
quiz_test_path = root / "test/quick_questions_cards_test.dart"
if not quiz_test_path.is_file():
    raise SystemExit("The quiz responsive-layout regression test is missing")
quiz_test_source = r'''import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sana_alayat/main.dart'
    show QuickQuestionsPage, QuizSessionPage, prefs;

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('quiz cards open 15-question sessions and allow progression',
      (tester) async {
    SharedPreferences.setMockInitialValues({});
    prefs = await SharedPreferences.getInstance();
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;

    await tester.pumpWidget(const MaterialApp(home: QuickQuestionsPage()));
    await tester.pumpAndSettle();

    const titles = <String>[
      'أسئلة أحكام التلاوة والتجويد',
      'أسئلة الحفظ',
      'أسئلة عامة عن القرآن',
    ];

    for (final title in titles) {
      expect(find.text(title), findsOneWidget);
      await tester.tap(find.text(title).first);
      await tester.pumpAndSettle();

      expect(find.byType(QuizSessionPage), findsOneWidget);
      expect(find.textContaining(' / ١٥'), findsOneWidget);

      final answers = find.byWidgetPredicate((widget) {
        if (widget is! InkWell) return false;
        final key = widget.key;
        return key is ValueKey<String> &&
            key.value.startsWith('quiz-answer-');
      });
      expect(answers.evaluate().length, inInclusiveRange(2, 4));

      final firstAnswer = answers.first;
      await tester.ensureVisible(firstAnswer);
      await tester.pumpAndSettle();
      await tester.tapAt(tester.getRect(firstAnswer).center);
      await tester.pumpAndSettle();

      final feedback = find.byWidgetPredicate((widget) {
        if (widget is! Text) return false;
        final value = widget.data ?? '';
        return value.startsWith('إجابة صحيحة') ||
            value.startsWith('الإجابة الصحيحة:');
      });
      expect(feedback, findsOneWidget,
          reason: 'Choosing an answer must display correct or incorrect feedback');

      final next = find.text('السؤال التالي');
      expect(next, findsOneWidget,
          reason: 'Feedback must enable moving to the next question');
      await tester.ensureVisible(next);
      await tester.pumpAndSettle();
      await tester.tap(next);
      await tester.pumpAndSettle();
      expect(find.textContaining('السؤال ٢ / ١٥'), findsOneWidget);

      await tester.pageBack();
      await tester.pumpAndSettle();
    }

    tester.view.resetPhysicalSize();
    tester.view.resetDevicePixelRatio();
  });
}
'''
quiz_test_path.write_text(quiz_test_source, encoding="utf-8")

main_path.write_text(main, encoding="utf-8")

# Move non-essential audio-service setup out of the critical app-launch path.
main = main_path.read_text(encoding="utf-8")
old_main = """Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await JustAudioBackground.init(
    androidNotificationChannelId: 'com.sanaalayat.quran_radio.audio',
    androidNotificationChannelName: 'إذاعات القرآن الكريم',
    androidNotificationOngoing: true,
  );
  prefs = await SharedPreferences.getInstance();
  await QuranUsageStats.instance.initialize(prefs, quranRadioPlayer);
  mode.value = prefs.getString('mode') ??
      ((prefs.getBool('night') ?? false) ? 'dark' : 'light');
  done.value = (prefs.getStringList('done') ?? const <String>[])
      .map(int.tryParse)
      .whereType<int>()
      .where((page) => page >= 1 && page <= totalPages)
      .toSet();
  runApp(const App());
}"""
new_main = """Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Preferences required by the existing UI are loaded before the first frame.
  prefs = await SharedPreferences.getInstance();
  mode.value = prefs.getString('mode') ??
      ((prefs.getBool('night') ?? false) ? 'dark' : 'light');
  done.value = (prefs.getStringList('done') ?? const <String>[])
      .map(int.tryParse)
      .whereType<int>()
      .where((page) => page >= 1 && page <= totalPages)
      .toSet();

  // Never let optional radio services prevent the Quran reader from opening.
  runApp(const App());
  unawaited(_initializeUsageStatsSafely());
  unawaited(_ensureAudioBackground());
}

Future<void> _initializeUsageStatsSafely() async {
  try {
    // Reuse the same initialization future so stats never race radio setup.
    await _ensureAudioBackground();
    await QuranUsageStats.instance.initialize(prefs, quranRadioPlayer);
  } catch (error, stack) {
    debugPrint('Usage statistics initialization skipped: $error\\n$stack');
  }
}

Future<void>? _audioBackgroundInitialization;

Future<void> _ensureAudioBackground() {
  return _audioBackgroundInitialization ??= JustAudioBackground.init(
    androidNotificationChannelId: 'com.sanaalayat.quran_radio.audio',
    androidNotificationChannelName: 'إذاعات القرآن الكريم',
    androidNotificationOngoing: true,
  ).catchError((Object error) {
    // Radio controls may be unavailable, but reading must remain usable.
    debugPrint('Background radio service initialization skipped: $error');
  });
}"""
if old_main not in main:
    raise SystemExit("Startup sequence did not match the expected reviewed version")
main = main.replace(old_main, new_main, 1)

# Initialize the background audio service only when the user opens a stream.
play_anchor = "  Future<void> _playStation(_QuranRadioStation station) async {"
if play_anchor in main:
    main = main.replace(
        play_anchor,
        play_anchor + "\n    await _ensureAudioBackground();",
        1,
    )
else:
    raise SystemExit("Could not locate the Quran radio play method")

# Render the complete quiz session in a single scrollable list.
# This removes vertical Flex overflow on short screens and in landscape mode.
quiz_class = main.find("class QuizSessionPage")
quiz_build = main.find("  @override\n  Widget build(BuildContext context) {", quiz_class)
quiz_end = main.find("// ---------- الإعدادات الموحدة ----------", quiz_build)
if quiz_class < 0 or quiz_build < 0 or quiz_end < 0:
    raise SystemExit("Could not isolate the quiz session build method")

new_quiz_build = r"""  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final question = _questions[_index];
    return Scaffold(
      appBar: AppBar(title: Text(_title)),
      body: SafeArea(
        child: _finished
            ? Center(
                child: SingleChildScrollView(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Icon(Icons.emoji_events_outlined, size: 62, color: gold),
                      const SizedBox(height: 12),
                      const Text('انتهى الاختبار', style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
                      const SizedBox(height: 8),
                      Text('درجتك: {{arabicDigits(_score)}} من {{arabicDigits(_questions.length)}}', style: const TextStyle(fontSize: 20)),
                      const SizedBox(height: 8),
                      Text('مجموع نقاطك: {{arabicDigits(_totalPoints)}}'),
                      const SizedBox(height: 18),
                      FilledButton.icon(
                        onPressed: _newQuiz,
                        icon: const Icon(Icons.refresh),
                        label: const Text('أسئلة جديدة'),
                      ),
                      TextButton(
                        onPressed: () => Navigator.pop(context),
                        child: const Text('العودة إلى أقسام الاختبار'),
                      ),
                    ],
                  ),
                ),
              )
            : ListView(
                padding: const EdgeInsets.fromLTRB(16, 10, 16, 18),
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          question.category,
                          style: const TextStyle(fontWeight: FontWeight.bold, color: teal),
                        ),
                      ),
                      Text('السؤال {{arabicDigits(_index + 1)}} / {{arabicDigits(_questions.length)}}'),
                    ],
                  ),
                  const SizedBox(height: 8),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(20),
                    child: LinearProgressIndicator(
                      value: (_index + (_answered ? 1 : 0)) / _questions.length,
                      minHeight: 7,
                    ),
                  ),
                  const SizedBox(height: 10),
                  Text(
                    'النقاط الصحيحة: {{arabicDigits(_score)}}   •   مجموع نقاطك: {{arabicDigits(_totalPoints)}}',
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                  const SizedBox(height: 12),
                  Card(
                    margin: EdgeInsets.zero,
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Text(
                        question.prompt,
                        textAlign: TextAlign.center,
                        style: const TextStyle(
                          fontSize: 19,
                          height: 1.8,
                          fontFamily: _appFontFamily,
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 10),
                  for (final option in question.options)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 7),
                      child: Material(
                        color: _optionColor(option, colors),
                        borderRadius: BorderRadius.circular(13),
                        child: InkWell(
                          key: ValueKey<String>('quiz-answer-$_index-$option'),
                          borderRadius: BorderRadius.circular(13),
                          onTap: () => _choose(option),
                          child: Container(
                            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 11),
                            decoration: BoxDecoration(
                              borderRadius: BorderRadius.circular(13),
                              border: Border.all(
                                color: _answered && option == question.answer
                                    ? teal
                                    : colors.outlineVariant,
                              ),
                            ),
                            child: Row(
                              children: [
                                Expanded(
                                  child: Text(
                                    option,
                                    style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600),
                                  ),
                                ),
                                if (_answered && option == question.answer)
                                  const Icon(Icons.check_circle, color: teal),
                                if (_answered && option == _selected && option != question.answer)
                                  const Icon(Icons.info_outline_rounded, color: Color(0xFF567783)),
                              ],
                            ),
                          ),
                        ),
                      ),
                    ),
                  if (_answered) ...[
                    const SizedBox(height: 2),
                    Text(
                      _selected == question.answer
                          ? 'إجابة صحيحة، لك نقطة واحدة.'
                          : 'الإجابة الصحيحة: {{question.answer}}',
                      style: TextStyle(
                        fontWeight: FontWeight.bold,
                        color: _selected == question.answer ? teal : const Color(0xFF567783),
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(question.explanation, style: const TextStyle(fontSize: 12, height: 1.5)),
                    const SizedBox(height: 10),
                  ],
                ],
              ),
      ),
      bottomNavigationBar: _answered && !_finished
          ? SafeArea(
              top: false,
              child: Padding(
                padding: const EdgeInsets.fromLTRB(16, 8, 16, 12),
                child: FilledButton(
                  onPressed: _next,
                  child: Text(_index == _questions.length - 1 ? 'عرض النتيجة' : 'السؤال التالي'),
                ),
              ),
            )
          : null,
    );
  }

"""
new_quiz_build = new_quiz_build.replace("{{", "$" + "{").replace("}}", "}")
main = main[:quiz_build] + new_quiz_build + "\n}\n\n" + main[quiz_end:]

main_path.write_text(main, encoding="utf-8")

# Remove obsolete package dependencies and all tafsir asset declarations.
pubspec_path = root / "pubspec.yaml"
pubspec = pubspec_path.read_text(encoding="utf-8")
lines = pubspec.splitlines()
lines = [
    line for line in lines
    if not re.match(r"^\s*(quran_tarteel|sqflite)\s*:", line)
    and "assets/tafsir/" not in line
]
pubspec = "\n".join(lines) + "\n"
if not re.search(r"^\s{2}recite_quran\s*:", pubspec, re.M):
    pubspec = pubspec.replace("  quran: 1.4.1\n", "  quran: 1.4.1\n  recite_quran: ^1.0.5\n  permission_handler: ^13.0.1\n", 1)
# Keep the permission plugin on the compatible Android 36 line.
# permission_handler 13.x pulls a platform plugin with a compileSdk 37
# requirement that is not supported by this Flutter/Android toolchain.
pubspec, permission_count = re.subn(
    r"(?m)^  permission_handler\s*:\s*.*$",
    "  permission_handler: ^12.0.3",
    pubspec,
    count=1,
)
if permission_count != 1:
    raise SystemExit("Could not pin the microphone permission plugin to 12.0.3")
if "recite_quran:" not in pubspec or "permission_handler: ^12.0.3" not in pubspec:
    raise SystemExit("Offline recitation dependencies are not pinned correctly")
model_asset = "    - assets/model/zipformer_p_arabic_v3.int8.onnx"
if model_asset not in pubspec:
    assets_anchor = "  assets:\n"
    if assets_anchor not in pubspec:
        raise SystemExit("Could not locate Flutter assets section")
    pubspec = pubspec.replace(assets_anchor, assets_anchor + model_asset + "\n", 1)
pubspec_path.write_text(pubspec, encoding="utf-8")

# Purge copied books, indexes, SQLite databases and licence files from the app tree.
for path in list(root.rglob("*")):
    if path.is_dir() and path.name.lower() == "tafsir":
        shutil.rmtree(path, ignore_errors=False)

# Tafsir-only widget tests are no longer relevant and must not compile against removed pages.
for test_path in (root / "test").glob("*.dart"):
    text = test_path.read_text(encoding="utf-8")
    if re.search(r"TafsirReaderPage|EmbeddedShiaTafsir|LocalArabicTafsir|tafsir_page_test|embedded_tafsir", text, re.I):
        test_path.unlink()

# Keep project documentation focused on the remaining Quran renderer and offline tracker.
data_sources = root / "DATA_SOURCES.md"
if data_sources.exists():
    text = data_sources.read_text(encoding="utf-8")
    first = text.find("## التفاسير ومعاني الكلمات")
    last = text.find("## الوقف والابتداء", first + 1) if first >= 0 else -1
    if first >= 0 and last >= 0:
        text = text[:first] + text[last:]
    text += (
        "\n\n## متابعة التلاوة دون اتصال\n"
        "- يستخدم التطبيق محرك recite_quran المحلي، دون مفتاح API أو تسجيل دخول.\n"
        "- نموذج Zipformer العربي مضمّن في حزمة Android ويُستخرج إلى مساحة التطبيق عند أول تهيئة.\n"
        "- تُحلّل المقاطع الصوتية على الجهاز؛ لا يُرفع صوت المستخدم إلى خادم.\n"
        "- التقييم الآلي مساعد تدريبي وقد يخطئ، ولا يغني عن العرض على معلّم متقن.\n"
    )
    data_sources.write_text(text, encoding="utf-8")

# A clean source tree must contain no tafsir UI, database package, or remote SDK identifiers.
for forbidden in ("quran_tarteel", "QURANLAB_KEY", "assets/tafsir/", "TafsirReaderPage", "EmbeddedShiaTafsir"):
    for check_path in [main_path, pubspec_path, root / "lib/recitation_tracking_page.dart"]:
        if check_path.exists() and forbidden in check_path.read_text(encoding="utf-8"):
            raise SystemExit(f"Residual removed-feature reference in {check_path}: {forbidden}")
if (root / "assets/tafsir").exists():
    raise SystemExit("Tafsir assets directory remains after cleanup")

print("TAFSIR_PURGE_AND_STARTUP_HARDENING_OK")
