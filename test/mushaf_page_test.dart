import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:qcf_quran/qcf_quran.dart' as qcf;
import 'package:sana_alayat/widgets/mushaf_page.dart';

Finder _qcfParagraphFinder() => find.byWidgetPredicate((widget) {
  if (widget is! RichText) return false;
  return widget.text.toPlainText().length > 20;
});

Widget _readerPage(int page, Size size) => MediaQuery(
  data: MediaQueryData(size: size),
  child: MaterialApp(
    home: Scaffold(
      body: MushafPage(
        lines: qcfPageLines(page),
        page: page,
        onPage: (_) {},
        onDone: () {},
        onSettings: () {},
        theme: const qcf.QcfThemeData(),
      ),
    ),
  ),
);

void main() {
  group('QCF Madani page layout', () {
    test('all 604 pages retain their original page text records', () {
      for (var page = 1; page <= 604; page++) {
        expect(
          qcfPageLines(page),
          isNotEmpty,
          reason: 'Missing QCF page data for page ' + page.toString(),
        );
      }
    });

    test('every ordinary page has exactly 15 original QCF lines', () {
      final exceptions = <int>{1, 2};
      final mismatches = <String>[];
      for (var page = 1; page <= 604; page++) {
        final lines = qcfPageLines(page);
        if (lines.isEmpty) {
          mismatches.add('page $page: no lines');
        } else if (!exceptions.contains(page) && lines.length != 15) {
          mismatches.add('page $page: ${lines.length} lines');
        }
      }
      expect(
        mismatches,
        isEmpty,
        reason: 'QCF page line data must remain fixed; first mismatches: ${mismatches.take(20).join(', ')}',
      );
    });

    testWidgets('standard QCF pages fit within the phone Mushaf viewport',
        (tester) async {
      const size = Size(390, 800);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;

      for (final page in [3, 50, 77, 106, 187, 221, 387, 591, 595, 604]) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();

        expect(_qcfParagraphFinder(), findsOneWidget,
            reason: 'QCF Arabic page text missing: ' + page.toString());

        final finder = _qcfParagraphFinder();
        final render = tester.renderObject<RenderParagraph>(finder);
        final pageViewport = tester.getSize(find.byType(qcf.PageviewQuran));

        expect(
          render.size.height,
          lessThanOrEqualTo(pageViewport.height + 1),
          reason: 'QCF page content exceeds its viewport: ' + page.toString(),
        );

        final pageRect = tester.getRect(find.byType(qcf.PageviewQuran));
        final buttonRect = tester.getRect(find.byType(FilledButton));
        expect(
          pageRect.bottom,
          lessThanOrEqualTo(buttonRect.top),
          reason: 'The completion button overlaps page ' + page.toString(),
        );
      }
    });

    testWidgets('Al-Fatiha and first Al-Baqarah page data remain exceptions',
        (tester) async {
      expect(qcfPageLines(1), isNotEmpty);
      expect(qcfPageLines(2), isNotEmpty);

      const size = Size(390, 800);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;
      for (final page in [1, 2]) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();
        expect(find.byType(qcf.PageviewQuran), findsOneWidget);
        final pageRect = tester.getRect(find.byType(qcf.PageviewQuran));
        final buttonRect = tester.getRect(find.byType(FilledButton));
        expect(pageRect.bottom, lessThanOrEqualTo(buttonRect.top));
      }
    });

    testWidgets('tablet uses the available page width and readable QCF font',
        (tester) async {
      const size = Size(1024, 1366);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;
      for (final page in [3, 50, 106, 591, 604]) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();

        final pageFinder = find.byType(qcf.PageviewQuran);
        final pageRect = tester.getRect(pageFinder);
        final buttonRect = tester.getRect(find.byType(FilledButton));
        final render = tester.renderObject<RenderParagraph>(_qcfParagraphFinder().first);
        final rich = tester.widget<RichText>(_qcfParagraphFinder().first);
        final pageFontSize = (rich.text as TextSpan).style?.fontSize ?? 0;

        expect(pageRect.width, greaterThan(600),
            reason: 'Tablet page is still artificially narrow.');
        expect(pageFontSize, greaterThan(25),
            reason: 'Tablet QCF text is still using the small-screen font.');
        expect(render.size.height, lessThanOrEqualTo(pageRect.height + 1));
        expect(pageRect.bottom, lessThanOrEqualTo(buttonRect.top));
      }
    });
  });
}
