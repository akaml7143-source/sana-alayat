from pathlib import Path
import re

MAIN = Path("lib/main.dart")
TEST = Path("test/firdaws_curriculum_test.dart")
MAIN_TEST = Path("test/khatma_school_refinements_test.dart")


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return source.replace(old, new, 1)


source = MAIN.read_text(encoding="utf-8")

# One authoritative message is shared by both Khatma entry points.
anchor = "const totalPages = 604;\n"
encouragement = """const String khatmaEncouragementText =
    'اقرأ القرآن كل يوم، ولو صفحةً واحدة؛ ليطمئن قلبك وتزهر روحك، ولا تكن ممن يشكو الرسول( صلى الله عليه وآله) إلى الله هجرانَهم للقرآن يوم القيامة:\\n\\n'
    '﴿وَقَالَ الرَّسُولُ يَا رَبِّ إِنَّ قَوْمِي اتَّخَذُوا هَٰذَا الْقُرْآنَ مَهْجُورًا﴾\\n'
    '[الفرقان: ٣٠]\\n\\n'
    'لا تهجر القرآن؛ فالقليل الدائم خيرٌ من الكثير المنقطع. ❤️';
"""
if "const String khatmaEncouragementText" not in source:
    source = replace_once(
        source, anchor, anchor + encouragement,
        "Define the exact Khatma encouragement text",
    )

pattern = re.compile(
    r"'اقرأ القرآن كل يوم، ولو صفحة واحدة؛ ليطمئن قلبك ويزهر، حتى لا تكون ممن ينطبق عليهم قول الله تعالى:\\n'\s*"
    r"'﴿وَقَالَ الرَّسُولُ يَا رَبِّ إِنَّ قَوْمِي اتَّخَذُوا هَٰذَا الْقُرْآنَ مَهْجُورًا﴾\\n'\s*"
    r"'\[الفرقان: 30\]\\n'\s*"
    r"'لا تهجر القرآن، فالقليل الدائم خير من الكثير المنقطع\. ❤️',"
)
source, replaced_messages = pattern.subn("khatmaEncouragementText,", source)
if replaced_messages != 2:
    raise SystemExit(
        "Expected the original message in both Khatma pages exactly twice; "
        f"found {replaced_messages}"
    )

# The heart number scales with the cell and remains smaller on both phones and tablets.
source = replace_once(
    source,
    """                    fontSize: 16,
                    fontWeight: FontWeight.w500,""",
    """                    fontSize: (size * 0.25).clamp(9.0, 12.0).toDouble(),
                    fontWeight: FontWeight.w500,""",
    "Reduce page number size inside Khatma hearts",
)

# A grade now owns one clearly defined destination page.
route_anchor = """  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('مدرسة الفردوس القرآنية')),"""
route_replacement = """  ];

  static Widget pageForClass(int classIndex) => switch (classIndex) {
        0 => const FirdawsFirstGradePage(),
        1 => const FirdawsClassPage(classIndex: 0),
        2 => const FirdawsClassPage(classIndex: 2),
        3 => const FirdawsClassPage(classIndex: 3),
        4 => const FirdawsClassPage(classIndex: 1),
        5 => const FirdawsWaqfIbtidaPage(),
        _ => throw RangeError.range(classIndex, 0, 5, 'classIndex'),
      };

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('مدرسة الفردوس القرآنية')),"""
source = replace_once(
    source, route_anchor, route_replacement,
    "Add a single explicit destination map for all six grades",
)

old_route = """                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => switch (item.classIndex) {
                    0 => const FirdawsFirstGradePage(),
                    1 => const FirdawsClassPage(classIndex: 0),
                    2 => const FirdawsClassPage(classIndex: 2),
                    3 => const FirdawsClassPage(classIndex: 3),
                    4 => const MakharijLettersPage(),
                    5 => const FirdawsWaqfIbtidaPage(),
                    _ => const FirdawsFirstGradePage(),
                  })),"""
new_route = """                onTap: () => Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (_) => pageForClass(item.classIndex),
                  ),
                ),"""
source = replace_once(source, old_route, new_route,
                      "Route each school row to its matching course")

# Support material no longer floats as unrelated extra rows on the school home.
old_support = """          const SizedBox(height: 8),
          const Text('مواد مساندة', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w900)),
          const SizedBox(height: 8),
          Card(
            child: ListTile(
              leading: const CircleAvatar(child: Icon(Icons.menu_book_rounded)),
              title: const Text('الدليل الشامل لأحكام التجويد', style: TextStyle(fontWeight: FontWeight.w900)),
              subtitle: const Text('مرجع يجمع أبواب التجويد في فصول مرتبة'),
              trailing: const Icon(Icons.chevron_left_rounded),
              onTap: () => Navigator.push(context, MaterialPageRoute(
                builder: (_) => const FirdawsTajweedRulesPage())),
            ),
          ),
          const SizedBox(height: 7),
          Card(
            child: ListTile(
              leading: const CircleAvatar(child: Icon(Icons.map_rounded)),
              title: const Text('خريطة مخارج الحروف التفاعلية', style: TextStyle(fontWeight: FontWeight.w900)),
              subtitle: const Text('استكشف الجوف والحلق واللسان والشفتين والخيشوم'),
              trailing: const Icon(Icons.chevron_left_rounded),
              onTap: () => Navigator.push(context, MaterialPageRoute(
                builder: (_) => const FirdawsInteractiveMapPage())),
            ),
          ),
          const Card(
            child: Padding(
              padding: EdgeInsets.all(13),
              child: Text(
                'التعليم وفق رواية حفص عن عاصم. المادة المكتوبة للمراجعة، أمّا الأداء الصحيح فيؤخذ بالتلقي والمشافهة على معلّم متقن.',
                textAlign: TextAlign.center, style: TextStyle(fontSize: 12, height: 1.7)),
            ),
          ),"""
new_support = """          const Card(
            child: Padding(
              padding: EdgeInsets.all(13),
              child: Text(
                'وُضعت المواد المساندة داخل الصف المرتبط بها: خريطة المخارج في الصف الخامس، والدليل الموسّع للتجويد ضمن دروس أحكام النون والميم. التعليم وفق رواية حفص عن عاصم، والأداء الصحيح يؤخذ بالتلقي والمشافهة على معلّم متقن.',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 12, height: 1.7),
              ),
            ),
          ),"""
source = replace_once(source, old_support, new_support,
                      "Move supporting resources into their relevant grades")

# The second grade is introductory only; it must not repeat the advanced curriculum.
old_beginner = """  Widget beginner(BuildContext context) => Column(children: [
    for (final section in tajweed)
      lesson(context, section.$1, section.$2.join('\\n'),
        _tajweedExamples[section.$1] ?? 'تُطبّق القاعدة على مواضعها في التلاوة مع التلقي والمشافهة.'),
  ]);"""
new_beginner = """  Widget beginner(BuildContext context) => Column(children: [
    lesson(
      context,
      '١. آداب تلاوة القرآن',
      'يتهيأ القارئ للقراءة بهدوء، ويحافظ على الترتيل والتدبر وحسن الاستماع، ويجتنب العجلة التي تخلّ بوضوح الحروف.',
      'وَرَتِّلِ الْقُرْآنَ تَرْتِيلًا',
    ),
    lesson(
      context,
      '٢. الاستعاذة',
      'يبدأ القارئ بالاستعاذة بالله من الشيطان الرجيم قبل الشروع في التلاوة؛ طلباً للحفظ والاستعانة بالله.',
      'أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ',
    ),
    lesson(
      context,
      '٣. البسملة',
      'يأتي بالبسملة عند ابتداء السور، عدا سورة التوبة، ويتعلم موضعها وأداءها الصحيح قبل الانتقال إلى أحكام التلاوة التفصيلية.',
      'بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ',
    ),
    lesson(
      context,
      '٤. البدء من أول السورة',
      'يتعلم القارئ التمييز بين افتتاح السورة والبدء من أثناء الآيات، ومراعاة الاستعاذة والموضع المناسب للبسملة.',
      'الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ',
    ),
    Card(
      margin: const EdgeInsets.only(top: 4, bottom: 10),
      child: const Padding(
        padding: EdgeInsets.all(12),
        child: Text(
          'هذه مرحلة تأسيسية. أحكام النون الساكنة والتنوين والميم في الصف الثالث، والمدود في الصف الرابع، ومخارج الحروف في الصف الخامس.',
          textAlign: TextAlign.center,
          style: TextStyle(height: 1.7, fontWeight: FontWeight.w600),
        ),
      ),
    ),
  ]);"""
source = replace_once(source, old_beginner, new_beginner,
                      "Make the second-grade curriculum introductory and fixed")

# The former all-topics beginner map is obsolete after the grade curriculum split.
source, removed_example_map = re.subn(
    r"\n  static const Map<String, String> _tajweedExamples = \{.*?\n  \};\n  static const makharij",
    "\n  static const makharij",
    source,
    count=1,
    flags=re.DOTALL,
)
if removed_example_map != 1:
    raise SystemExit(
        "Could not remove the now-unused legacy cross-grade tajweed example map"
    )

# Add relevant supplementary resources directly at the end of their course page.
support_anchor = """          body,
          if (classIndex == 1)
            const Padding(
              padding: EdgeInsets.only(top: 6),
              child: Text(
                'ملاحظة: لم نضع صوتاً آلياً بديلاً عن التلاوة الصحيحة؛ ستُربط أمثلة صوتية مسجلة من مصدر تعليمي موثوق عند توفيرها.',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 11, color: Colors.blueGrey, height: 1.5),
              ),
            ),"""
support_replacement = """          body,
          if (classIndex == 1)
            Card(
              margin: const EdgeInsets.only(top: 8, bottom: 10),
              child: ListTile(
                leading: const CircleAvatar(child: Icon(Icons.map_rounded)),
                title: const Text('خريطة مخارج الحروف التفاعلية',
                    style: TextStyle(fontWeight: FontWeight.w900)),
                subtitle: const Text(
                    'مادة تطبيقية مساندة للصف الخامس: الجوف والحلق واللسان والشفتان والخيشوم.'),
                trailing: const Icon(Icons.chevron_left_rounded),
                onTap: () => Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (_) => const FirdawsInteractiveMapPage(),
                  ),
                ),
              ),
            ),
          if (classIndex == 2)
            Card(
              margin: const EdgeInsets.only(top: 8, bottom: 10),
              child: ListTile(
                leading: const CircleAvatar(child: Icon(Icons.menu_book_rounded)),
                title: const Text('الدليل المساند لأحكام التجويد',
                    style: TextStyle(fontWeight: FontWeight.w900)),
                subtitle: const Text(
                    'تفصيل إضافي ومراجعة منظمة لأبواب التجويد المرتبطة بدروس هذا الصف.'),
                trailing: const Icon(Icons.chevron_left_rounded),
                onTap: () => Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (_) => const FirdawsTajweedRulesPage(),
                  ),
                ),
              ),
            ),
          if (classIndex == 1)
            const Padding(
              padding: EdgeInsets.only(top: 6),
              child: Text(
                'ملاحظة: لم نضع صوتاً آلياً بديلاً عن التلاوة الصحيحة؛ ستُربط أمثلة صوتية مسجلة من مصدر تعليمي موثوق عند توفيرها.',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 11, color: Colors.blueGrey, height: 1.5),
              ),
            ),"""
source = replace_once(source, support_anchor, support_replacement,
                      "Place makharij map in grade five and tajweed reference in grade three")

MAIN.write_text(source, encoding="utf-8")

# Regressions: explicit route map, grade boundaries, heart text and radio card.
curriculum_test = r'''import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sana_alayat/main.dart' show FirdawsClassPage, FirdawsQuranSchoolPage;

void main() {
  test('Firdaws school rows are six sequential curriculum stages', () {
    final titles = FirdawsQuranSchoolPage.classes.map((item) => item.title).toList();
    expect(titles, equals([
      'الصف الأول: التهجّي والحركات وعلامات الوقف',
      'الصف الثاني: مبادئ التلاوة والاستعاذة والبسملة',
      'الصف الثالث: أحكام النون الساكنة والتنوين والميم',
      'الصف الرابع: أحكام المدود وأنواعها',
      'الصف الخامس: مخارج الحروف وصفاتها',
      'الصف السادس: الوقف والابتداء',
    ]));
    expect(titles, isNot(contains('خريطة مخارج الحروف التفاعلية')));
  });

  test('each school row opens its corresponding fixed course page', () {
    final gradeTwo = FirdawsQuranSchoolPage.pageForClass(1) as FirdawsClassPage;
    final gradeThree = FirdawsQuranSchoolPage.pageForClass(2) as FirdawsClassPage;
    final gradeFour = FirdawsQuranSchoolPage.pageForClass(3) as FirdawsClassPage;
    final gradeFive = FirdawsQuranSchoolPage.pageForClass(4) as FirdawsClassPage;

    expect(gradeTwo.classIndex, 0);
    expect(gradeThree.classIndex, 2);
    expect(gradeFour.classIndex, 3);
    expect(gradeFive.classIndex, 1);
    expect(FirdawsQuranSchoolPage.pageForClass(0).runtimeType.toString(),
        'FirdawsFirstGradePage');
    expect(FirdawsQuranSchoolPage.pageForClass(5).runtimeType.toString(),
        'FirdawsWaqfIbtidaPage');
    expect(() => FirdawsQuranSchoolPage.pageForClass(6), throwsRangeError);
  });

  testWidgets('second grade stays within introductory recitation topics', (tester) async {
    tester.view.physicalSize = const Size(412, 915);
    tester.view.devicePixelRatio = 1;
    await tester.pumpWidget(const MaterialApp(home: FirdawsClassPage(classIndex: 0)));
    await tester.pumpAndSettle();

    for (final title in [
      '١. آداب تلاوة القرآن',
      '٢. الاستعاذة',
      '٣. البسملة',
      '٤. البدء من أول السورة',
    ]) {
      expect(find.text(title), findsOneWidget, reason: title);
    }
    expect(find.text('١. الإظهار الحلقي'), findsNothing);
    expect(find.text('١. المد الطبيعي (الأصلي)'), findsNothing);
    expect(find.text('خريطة مخارج الحروف التفاعلية'), findsNothing);

    tester.view.resetPhysicalSize();
    tester.view.resetDevicePixelRatio();
  });

  testWidgets('fourth grade contains the complete core madd curriculum', (tester) async {
    tester.view.physicalSize = const Size(412, 915);
    tester.view.devicePixelRatio = 1;
    await tester.pumpWidget(const MaterialApp(home: FirdawsClassPage(classIndex: 3)));
    await tester.pumpAndSettle();

    await tester.tap(find.text('١. المد الطبيعي (الأصلي)'));
    await tester.pumpAndSettle();
    expect(find.textContaining('قَالَ'), findsOneWidget);

    for (final title in [
      '١. المد الطبيعي (الأصلي)',
      '٢. المد الواجب المتصل',
      '٣. المد الجائز المنفصل',
      '٤. مد البدل',
      '٥. المد العارض للسكون',
      '٦. المد اللازم الكلمي',
      '٧. المد اللازم الحرفي',
      '٨. مد اللين',
      '٩. صلة هاء الضمير',
      '١٠. مد العوض',
      '١١. مد التمكين',
    ]) {
      await tester.scrollUntilVisible(
        find.text(title), 240,
        scrollable: find.byType(Scrollable).first,
      );
      expect(find.text(title), findsOneWidget, reason: title);
    }

    tester.view.resetPhysicalSize();
    tester.view.resetDevicePixelRatio();
  });
}
'''
TEST.write_text(curriculum_test, encoding="utf-8")

main_test = r'''import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:sana_alayat/main.dart'
    show khatmaEncouragementText;

void main() {
  test('Khatma card uses the exact requested Arabic encouragement', () {
    expect(
      khatmaEncouragementText,
      'اقرأ القرآن كل يوم، ولو صفحةً واحدة؛ ليطمئن قلبك وتزهر روحك، ولا تكن ممن يشكو الرسول( صلى الله عليه وآله) إلى الله هجرانَهم للقرآن يوم القيامة:\n\n'
      '﴿وَقَالَ الرَّسُولُ يَا رَبِّ إِنَّ قَوْمِي اتَّخَذُوا هَٰذَا الْقُرْآنَ مَهْجُورًا﴾\n'
      '[الفرقان: ٣٠]\n\n'
      'لا تهجر القرآن؛ فالقليل الدائم خيرٌ من الكثير المنقطع. ❤️',
    );
  });

  test('both Khatma pages share the same encouragement text', () async {
    final source = await File('lib/main.dart').readAsString();

    expect(source, contains('class KhatmaPage'));
    expect(source, contains('class KhatmaProgressPage'));
    expect(source.split('khatmaEncouragementText,').length - 1, 2);
  });

  test('heart numbers are responsively smaller than the former fixed size',
      () async {
    final source = await File('lib/main.dart').readAsString();

    expect(source, contains(
      'fontSize: (size * 0.25).clamp(9.0, 12.0).toDouble(),',
    ));
    expect(source, isNot(contains('fontSize: 16,\n                    fontWeight: FontWeight.w500,')));
  });

  test('radio station rows remain grouped inside the direct-radio card',
      () async {
    final source = await File('lib/main.dart').readAsString();
    final keyPosition = source.indexOf('key: _radioStationsKey');
    expect(keyPosition, greaterThanOrEqualTo(0));

    final cardStart = source.lastIndexOf('Card(', keyPosition);
    final cardEnd = source.indexOf('const SizedBox(height: 12)', keyPosition);
    expect(cardStart, greaterThanOrEqualTo(0));
    expect(cardEnd, greaterThan(keyPosition));

    final radioCard = source.substring(cardStart, cardEnd);
    expect(radioCard, contains('إذاعات قرآنية مباشرة'));
    expect(radioCard, contains('_quranRadioStations[index]'));
    expect(radioCard, contains('for (var index = 0; index < _quranRadioStations.length; index++)'));
  });

  test('school supplementary resources are embedded in their correct grades',
      () async {
    final source = await File('lib/main.dart').readAsString();

    final schoolStart = source.indexOf('class FirdawsQuranSchoolPage');
    final classPageStart = source.indexOf('class FirdawsClassPage', schoolStart);
    final schoolSource = source.substring(schoolStart, classPageStart);

    expect(schoolSource, contains('pageForClass(item.classIndex)'));
    expect(schoolSource, contains('الصف الخامس'));
    expect(schoolSource, contains('المواد المساندة داخل الصف المرتبط بها'));
    expect(schoolSource, isNot(contains("title: const Text('خريطة مخارج الحروف التفاعلية'")));
    expect(schoolSource, isNot(contains("title: const Text('الدليل الشامل لأحكام التجويد'")));

    final gradeBody = source.substring(classPageStart);
    expect(gradeBody, contains('if (classIndex == 1)'));
    expect(gradeBody, contains('FirdawsInteractiveMapPage()'));
    expect(gradeBody, contains('if (classIndex == 2)'));
    expect(gradeBody, contains('FirdawsTajweedRulesPage()'));
    expect(gradeBody, contains('١. آداب تلاوة القرآن'));
    expect(gradeBody, contains('١. الإظهار الحلقي'));
    expect(gradeBody, contains('١. المد الطبيعي (الأصلي)'));
  });
}
'''
MAIN_TEST.write_text(main_test, encoding="utf-8")

print("DEC16_KHATMA_SCHOOL_RADIO_PATCH_APPLIED")
