import 'package:flutter_test/flutter_test.dart';
import 'package:sana_alayat/widgets/mushaf_page.dart';

void main() {
  group('QCF Madani page data', () {
    test('pages 3 through 604 contain exactly 15 encoded lines', () {
      final invalidPages = <String>[];

      for (var page = 3; page <= 604; page++) {
        final lines = qcfPageLines(page);
        if (lines.length != 15) {
          invalidPages.add(page.toString() + ':' + lines.length.toString());
        }
      }

      expect(
        invalidPages,
        isEmpty,
        reason: 'Standard pages must contain exactly 15 lines. Failures: ' +
            invalidPages.join(', '),
      );
    });

    test('Al-Fatiha and the first Al-Baqarah page remain exceptions', () {
      expect(qcfPageLines(1), isNotEmpty);
      expect(qcfPageLines(2), isNotEmpty);
    });

    test('page numbers outside 1 through 604 are rejected', () {
      expect(() => qcfPageLines(0), throwsRangeError);
      expect(() => qcfPageLines(605), throwsRangeError);
    });
  });
}
