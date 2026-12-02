import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:qcf_quran/qcf_quran.dart' as qcf;
import 'package:sana_alayat/widgets/mushaf_page.dart';

Finder _qcfParagraphFinder() {
  return find.byWidgetPredicate((widget) {
    if (widget is! RichText || widget.text is! TextSpan) return false;
    final span = widget.text as TextSpan;
    return span.style?.fontFamily?.startsWith('QCF_P') ?? false;
  });
}

Widget _readerPage(int page, Size size) {
  return MediaQuery(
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
}

void main() {
  group('QCF Madani page rendering', () {
    testWidgets('every standard page renders 15 visible lines in phone layout',
        (tester) async {
      const size = Size(390, 800);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;

      final failures = <String>[];
      for (var page = 3; page <= 604; page++) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();

        final finder = _qcfParagraphFinder();
        if (finder.evaluate().isEmpty) {
          failures.add(page.toString() + ':no-QCF-paragraph');
          continue;
        }

        final render = tester.renderObject<RenderParagraph>(finder);
        final lineCount = render.computeLineMetrics().length;
        final pageViewport = tester.getSize(find.byType(qcf.PageviewQuran));
        final contentHeight = render.size.height;

        if (lineCount != 15 || contentHeight > pageViewport.height + 1) {
          failures.add(
            page.toString() +
            ':lines=' + lineCount.toString() +
            ',content=' + contentHeight.toStringAsFixed(1) +
            ',viewport=' + pageViewport.height.toStringAsFixed(1),
          );
        }
      }

      expect(
        failures,
        isEmpty,
        reason: 'Standard pages must render 15 lines within their viewport: ' +
            failures.join('; '),
      );
    });

    testWidgets('first two pages remain explicit exceptions and render',
        (tester) async {
      const size = Size(390, 800);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;
      for (final page in [1, 2]) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();
        expect(_qcfParagraphFinder(), findsOneWidget);
      }
    });

    testWidgets('representative pages retain 15 lines on a tablet',
        (tester) async {
      const size = Size(1024, 1366);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;
      for (final page in [3, 50, 106, 187, 591, 595, 604]) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();
        final finder = _qcfParagraphFinder();
        expect(finder, findsOneWidget);
        final render = tester.renderObject<RenderParagraph>(finder);
        expect(
          render.computeLineMetrics().length,
          15,
          reason: 'Tablet page ' + page.toString(),
        );
        final pageViewport = tester.getSize(find.byType(qcf.PageviewQuran));
        expect(render.size.height, lessThanOrEqualTo(pageViewport.height + 1));
      }
    });
  });
}
