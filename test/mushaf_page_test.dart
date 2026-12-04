import 'dart:ui' show BoxHeightStyle, BoxWidthStyle;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:test_api/scaffolding.dart' show Timeout;
import 'package:qcf_quran/qcf_quran.dart' as qcf;
import 'package:sana_alayat/widgets/mushaf_page.dart';

Finder _qcfParagraphFinder() => find.byWidgetPredicate((widget) {
  if (widget is! RichText) return false;
  return widget.text.toPlainText().length > 20;
});

int _visualLineCount(RenderParagraph paragraph) {
  // Include both text glyph rows and inline WidgetSpan rows such as surah
  // headings. These are RenderBox children and can be omitted from selection boxes.
  final plainText = paragraph.text.toPlainText(includePlaceholders: true);
  if (plainText.isEmpty) return 0;
  final segments = plainText.split('\n');
  final nonEmptySegments =
      segments.where((line) => line.trim().isNotEmpty).length;
  final boxes = paragraph.getBoxesForSelection(
    TextSelection(baseOffset: 0, extentOffset: plainText.length),
    boxHeightStyle: BoxHeightStyle.tight,
    boxWidthStyle: BoxWidthStyle.tight,
  );
  final lineTops = <double>[];

  void addTop(double y) {
    if (!lineTops.any((top) => (top - y).abs() < 1.5)) {
      lineTops.add(y);
    }
  }

  for (final box in boxes) {
    addTop(box.top);
  }

  RenderBox? child = paragraph.firstChild;
  while (child != null) {
    final data = child.parentData! as TextParentData;
    final offset = data.offset;
    if (offset != null) addTop(offset.dy);
    child = data.nextSibling;
  }

  final wrappedRows = lineTops.length > nonEmptySegments
      ? lineTops.length - nonEmptySegments
      : 0;
  return segments.length + wrappedRows;
}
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
        sp: 0.86,
        theme: const qcf.QcfThemeData(),
      ),
    ),
  ),
);

Future<List<String>> _verifyDevice(
  WidgetTester tester,
  Size size,
  String deviceName,
) async {
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  final failures = <String>[];

  for (var page = 1; page <= 604; page++) {
    if (qcfPageLines(page).isEmpty) {
      failures.add('$deviceName page $page: missing QCF source data');
      continue;
    }

    await tester.pumpWidget(_readerPage(page, size));
    await tester.pump();
    await tester.pumpAndSettle();

    final paragraphFinder = _qcfParagraphFinder();
    if (paragraphFinder.evaluate().length != 1) {
      failures.add('$deviceName page $page: QCF paragraph not found');
      continue;
    }

    final paragraph = tester.renderObject<RenderParagraph>(paragraphFinder);
    // Count explicit QCF text rows with TextPainter, then include the
    // separate inline surah header/basmala rows from the page's range data.
    InlineSpan? plainSpan(InlineSpan span) {
      if (span is! TextSpan) return null;
      return TextSpan(
        text: span.text,
        style: span.style,
        children: span.children
            ?.map(plainSpan)
            .whereType<InlineSpan>()
            .toList(growable: false),
      );
    }
    final plain = plainSpan(paragraph.text);
    final rowPainter = TextPainter(
      text: plain,
      textScaler: paragraph.textScaler,
      textAlign: TextAlign.center,
      textDirection: TextDirection.rtl,
      locale: const Locale('ar'),
    )..layout(maxWidth: double.infinity);
    final glyphRows = rowPainter.computeLineMetrics().length;
    rowPainter.dispose();
    var inlineRows = 0;
    for (var rangeIndex = 0; rangeIndex < qcf.getPageData(page).length; rangeIndex++) {
      final range = qcf.getPageData(page)[rangeIndex] as Map;
      if (int.parse(range['start'].toString()) == 1) {
        inlineRows += 1;
        if (page != 1 && page != 187) inlineRows += 1;
        if (rangeIndex > 0) inlineRows += 1;
      }
    }
    final lines = glyphRows + inlineRows;
    if (page > 2 && lines != 15) {
      failures.add('$deviceName page $page: $lines source rows; expected 15');
    }
    if (page <= 2 && qcfPageLines(page).isEmpty) {
      failures.add('$deviceName page $page: exception page text is empty');
    }

    final pageRect = tester.getRect(find.byType(qcf.PageviewQuran));
    final settingsRect = tester.getRect(find.byTooltip('الإعدادات'));
    final doneRect = tester.getRect(find.byType(FilledButton));

    if (settingsRect.bottom > pageRect.top + 0.5) {
      failures.add('$deviceName page $page: settings control overlaps Quran page');
    }
    if (pageRect.bottom > doneRect.top + 0.5) {
      failures.add('$deviceName page $page: completion button overlaps Quran page');
    }
    if (pageRect.width <= 0 || pageRect.width > size.width + 1) {
      failures.add('$deviceName page $page: invalid responsive width ${pageRect.width}');
    }

    // Measure the paragraph's true unwrapped intrinsic width. Selection
    // boxes for custom QCF page fonts may include placeholder offsets and are
    // not reliable for determining horizontal overflow.
    if (page > 2) {
      InlineSpan? removeInlineWidgets(InlineSpan span) {
        if (span is! TextSpan) return null;
        final children = span.children
            ?.map(removeInlineWidgets)
            .whereType<InlineSpan>()
            .toList();
        return TextSpan(
          text: span.text,
          style: span.style,
          children: children,
        );
      }

      final textOnlySpan = removeInlineWidgets(paragraph.text);
      if (textOnlySpan != null) {
        final linePainter = TextPainter(
          text: textOnlySpan,
          textScaler: paragraph.textScaler,
          textAlign: TextAlign.center,
          textDirection: TextDirection.rtl,
          locale: const Locale('ar'),
        )..layout(maxWidth: double.infinity);
        final maxLineWidth = linePainter.computeLineMetrics().fold<double>(
          0.0,
          (maximum, metric) =>
              metric.width > maximum ? metric.width : maximum,
        );
        linePainter.dispose();
        if (maxLineWidth > pageRect.width + 1) {
          final styleFont =
              (paragraph.text as TextSpan).style?.fontSize ?? 0.0;
          failures.add(
            '$deviceName page $page: rendered QCF line width '
            '${maxLineWidth.toStringAsFixed(1)} exceeds '
            'page width ${pageRect.width.toStringAsFixed(1)} '
            'at font ${styleFont.toStringAsFixed(2)}',
          );
        }
      }

      RenderBox? inlineChild = paragraph.firstChild;
      while (inlineChild != null) {
        if (inlineChild.size.width > pageRect.width + 1) {
          failures.add(
            '$deviceName page $page: inline heading width '
            '${inlineChild.size.width.toStringAsFixed(1)} exceeds '
            'page width ${pageRect.width.toStringAsFixed(1)}',
          );
          break;
        }
        final childData = inlineChild.parentData! as TextParentData;
        inlineChild = childData.nextSibling;
      }
      if (paragraph.size.height > pageRect.height + 1) {
        failures.add(
          '$deviceName page $page: text height '
          '${paragraph.size.height.toStringAsFixed(1)} exceeds '
          'page height ${pageRect.height.toStringAsFixed(1)}',
        );
      }
    }
  }
  return failures;
}

void main() {
  group('QCF Madani 604-page responsive layout', () {
    test('all 604 pages retain their original QCF source data', () {
      for (var page = 1; page <= 604; page++) {
        expect(qcfPageLines(page), isNotEmpty,
            reason: 'Missing QCF page data: $page');
      }
    });

    testWidgets(
      'every page preserves its original lines on phone and tablet sizes',
      (tester) async {
        final devices = <(String, Size)>[
          ('compact phone portrait', const Size(320, 720)),
          ('standard phone portrait', const Size(390, 844)),
          ('large phone portrait', const Size(430, 932)),
          ('small tablet portrait', const Size(768, 1024)),
          ('tablet portrait', const Size(1024, 1366)),
          ('phone landscape', const Size(720, 360)),
          ('tablet landscape', const Size(1366, 1024)),
        ];

        for (final device in devices) {
          final failures = await _verifyDevice(tester, device.$2, device.$1);
          expect(failures, isEmpty, reason: failures.take(50).join('; '));
        }

        tester.view.resetPhysicalSize();
        tester.view.resetDevicePixelRatio();
      },
      timeout: const Timeout(Duration(minutes: 20)),
    );
  });
}
