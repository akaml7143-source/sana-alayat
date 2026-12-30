#!/usr/bin/env python3
"""Write the strengthened Quran integrity suite after project archive restoration."""
from pathlib import Path

path = Path("test/mushaf_text_integrity_test.dart")
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(r'''import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mushaf_text/mushaf_text.dart' as mushaf;
// ignore: implementation_imports
import 'package:mushaf_text/src/mushaf_layout.dart'
    show MushafLineIndex, buildPageTokens;

const expectedAyahCounts = <int>[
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

  test('V22 is the registered typeface used by the Mushaf renderer', () async {
    expect(mushaf.mushafFontFamily, 'KFGQPCUthmanicHafsV22');
    final font = await rootBundle.load(
      'assets/fonts/kfgqpc_uthmanic_hafs_v22.ttf',
    );
    expect(font.lengthInBytes, greaterThan(100000));
  });

  test('all surahs and ayahs have the canonical counts and order', () async {
    final ayahs = await mushaf.Quran.ayahs();
    expect(ayahs.length, 6236);
    expect(mushaf.Quran.surahs.length, 114);
    expect(expectedAyahCounts.length, 114);
    expect(expectedAyahCounts.reduce((a, b) => a + b), 6236);
    expect(ayahs.map((a) => a.id).toSet().length, 6236);

    final actualCounts = List<int>.filled(115, 0);
    for (var i = 0; i < ayahs.length; i++) {
      final ayah = ayahs[i];
      expect(ayah.id, i + 1, reason: 'Global ayah sequence');
      expect(ayah.surah, inInclusiveRange(1, 114));
      expect(ayah.number, greaterThan(0));
      expect(ayah.page, inInclusiveRange(1, 604));
      actualCounts[ayah.surah]++;
      if (i > 0) {
        final previous = ayahs[i - 1];
        if (ayah.surah == previous.surah) {
          expect(ayah.number, previous.number + 1);
        } else {
          expect(ayah.surah, previous.surah + 1);
          expect(ayah.number, 1);
        }
      }
    }
    expect(ayahs.first.surah, 1);
    expect(ayahs.first.number, 1);
    expect(ayahs.last.surah, 114);
    expect(ayahs.last.number, 6);
    for (var surah = 1; surah <= 114; surah++) {
      expect(actualCounts[surah], expectedAyahCounts[surah - 1]);
      expect(mushaf.Quran.surah(surah).nameArabic, isNotEmpty);
    }
  });

  test('Isra 17:7 retains the miniature waw and maddah notation', () async {
    final ayahs = await mushaf.Quran.ayahs();
    final verse = ayahs.firstWhere((ayah) => ayah.surah == 17 && ayah.number == 7);
    expect(verse.text, contains('لِيَسُـۥٓـُٔوا۟'));
  });

  test('all 604 pages preserve every ayah and line token position', () async {
    final layouts = await MushafLineIndex.load();
    expect(layouts.length, 604);
    final seen = <int>{};
    for (var page = 1; page <= 604; page++) {
      final layout = layouts[page];
      expect(layout, isNotNull, reason: 'Missing page layout');
      expect(layout!.lineCount, page <= 2 ? 8 : 15);
      final pageAyahs = await mushaf.Quran.page(page);
      expect(pageAyahs, isNotEmpty, reason: 'Empty page');
      expect(pageAyahs.every((a) => a.page == page), isTrue);
      for (final ayah in pageAyahs) {
        expect(seen.add(ayah.id), isTrue, reason: 'Duplicate ayah on pages');
      }
      final tokens = buildPageTokens(pageAyahs, mushaf.toArabicNumerals);
      final sliced = layout.sliceTokens(tokens);
      expect(sliced, isNotNull,
          reason: 'Page word/ayah-marker positions do not match layout');
      expect(sliced!.values.fold<int>(0, (sum, line) => sum + line.length),
          tokens.length);
    }
    expect(seen.length, 6236);
    expect(seen.contains(1), isTrue);
    expect(seen.contains(6236), isTrue);
  });

  testWidgets('Mushaf pages paint at phone and tablet sizes', (tester) async {
    const devices = <Size>[
      Size(320, 720),
      Size(432, 900),
      Size(768, 1024),
      Size(1024, 768),
    ];
    const pages = <int>[1, 2, 3, 166, 604];
    await tester.runAsync(() async {
      await mushaf.Quran.ayahs();
      await MushafLineIndex.load();
    });
    for (final size in devices) {
      tester.view.physicalSize = size;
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
        expect(tester.takeException(), isNull, reason: 'Mushaf page paint');
        expect(
          find.descendant(
            of: find.byType(mushaf.MushafPage),
            matching: find.byType(CustomPaint),
          ),
          findsOneWidget,
        );
      }
    }
    tester.view.resetPhysicalSize();
    tester.view.resetDevicePixelRatio();
  });
}
''', encoding="utf-8")
print("Installed canonical count/order checks, all-page token/layout checks and multi-device Mushaf smoke tests.")
