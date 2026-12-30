import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mushaf_text/mushaf_text.dart' as mushaf;
// ignore: implementation_imports
import 'package:mushaf_text/src/mushaf_layout.dart'
    show MushafLineIndex, buildPageTokens;

const _expectedAyahCounts = <int>[
  7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52,
  99, 128, 111, 110, 98, 135, 112, 78, 118, 64, 77, 227, 93, 88,
  69, 60, 34, 30, 73, 54, 45, 83, 182, 88, 75, 85, 54, 53, 89, 59,
  37, 35, 38, 29, 18, 45, 60, 49, 62, 55, 78, 96, 29, 22, 24, 13,
  14, 11, 11, 18, 12, 12, 30, 52, 52, 44, 28, 28, 20, 56, 40, 31,
  50, 40, 46, 42, 29, 19, 36, 25, 22, 17, 19, 26, 30, 20, 15, 21,
  11, 8, 8, 19, 5, 8, 8, 11, 11, 8, 3, 9, 5, 4, 7, 3, 6, 3, 5, 4, 5, 6,
];

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('the actual Mushaf renderer is bound to the requested V22 font', () async {
    expect(mushaf.mushafFontFamily, 'KFGQPCUthmanicHafsV22');
    final font = await rootBundle.load(
      'assets/fonts/kfgqpc_uthmanic_hafs_v22.ttf',
    );
    expect(font.lengthInBytes, greaterThan(100000));
  });

  test('the complete Quran data has the canonical surahs and ayah sequence', () async {
    final ayahs = await mushaf.Quran.ayahs();
    expect(ayahs.length, 6236);
    expect(mushaf.Quran.surahs.length, 114);
    expect(_expectedAyahCounts.length, 114);
    expect(_expectedAyahCounts.reduce((a, b) => a + b), 6236);
    expect(ayahs.map((a) => a.id).toSet().length, 6236);

    final actualCounts = List<int>.filled(115, 0);
    for (var i = 0; i < ayahs.length; i++) {
      final ayah = ayahs[i];
      expect(ayah.id, i + 1, reason: 'Global ayah id');
      expect(ayah.surah, inInclusiveRange(1, 114));
      expect(ayah.number, greaterThan(0));
      expect(ayah.page, inInclusiveRange(1, 604));
      actualCounts[ayah.surah]++;
      if (i > 0) {
        final previous = ayahs[i - 1];
        if (ayah.surah == previous.surah) {
          expect(ayah.number, previous.number + 1,
              reason: 'Ayah sequence');
        } else {
          expect(ayah.surah, previous.surah + 1,
              reason: 'Surah sequence');
          expect(ayah.number, 1, reason: 'First ayah of surah');
        }
      }
    }
    expect(ayahs.first.surah, 1);
    expect(ayahs.first.number, 1);
    expect(ayahs.last.surah, 114);
    expect(ayahs.last.number, 6);
    for (var surah = 1; surah <= 114; surah++) {
      expect(actualCounts[surah], _expectedAyahCounts[surah - 1],
          reason: 'Ayah count in surah');
      expect(mushaf.Quran.surah(surah).nameArabic, isNotEmpty);
    }
  });

  test('all 604 pages preserve every ayah and word token position', () async {
    final layouts = await MushafLineIndex.load();
    expect(layouts.length, 604);
    final seenAyahIds = <int>{};

    for (var page = 1; page <= 604; page++) {
      final layout = layouts[page];
      expect(layout, isNotNull, reason: 'Missing layout page');
      expect(layout!.lineCount, page <= 2 ? 8 : 15,
          reason: 'Printed row count on page');

      final pageAyahs = await mushaf.Quran.page(page);
      expect(pageAyahs, isNotEmpty, reason: 'Page has no ayahs');
      expect(pageAyahs.every((a) => a.page == page), isTrue);
      for (final ayah in pageAyahs) {
        expect(seenAyahIds.add(ayah.id), isTrue,
            reason: 'Duplicate ayah across pages');
      }

      final tokens = buildPageTokens(pageAyahs, mushaf.toArabicNumerals);
      final sliced = layout.sliceTokens(tokens);
      expect(sliced, isNotNull,
          reason: 'Word/ayah-end token mismatch on page');
      expect(sliced!.values.fold<int>(0, (sum, line) => sum + line.length),
          tokens.length, reason: 'Token loss or duplication on page');
    }
    expect(seenAyahIds.length, 6236);
    expect(seenAyahIds.contains(1), isTrue);
    expect(seenAyahIds.contains(6236), isTrue);
  });

  testWidgets('Mushaf pages render on phone and tablet sizes without exceptions',
      (tester) async {
    final devices = <(String, Size)>[
      ('compact phone', const Size(320, 720)),
      ('standard phone', const Size(432, 900)),
      ('portrait tablet', const Size(768, 1024)),
      ('landscape tablet', const Size(1024, 768)),
    ];
    const pages = <int>[1, 2, 3, 166, 604];

    await tester.runAsync(() async {
      await mushaf.Quran.ayahs();
      await MushafLineIndex.load();
    });

    for (final device in devices) {
      tester.view.physicalSize = device.$2;
      tester.view.devicePixelRatio = 1;
      for (final page in pages) {
        await tester.pumpWidget(
          MaterialApp(
            home: Scaffold(
              body: SizedBox.expand(
                child: ColoredBox(
                  color: mushaf.MushafColors.light.paper,
                  child: mushaf.MushafPage(page: page, maxFontSize: 36),
                ),
              ),
            ),
          ),
        );
        for (var frame = 0; frame < 5; frame++) {
          await tester.pump(const Duration(milliseconds: 20));
        }
        expect(tester.takeException(), isNull, reason: 'Page paint exception');
        expect(
          find.descendant(
            of: find.byType(mushaf.MushafPage),
            matching: find.byType(CustomPaint),
          ),
          findsOneWidget,
          reason: 'Page did not reach the text painter',
        );
      }
    }
    tester.view.resetPhysicalSize();
    tester.view.resetDevicePixelRatio();
  });
}
