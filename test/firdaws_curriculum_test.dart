import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sana_alayat/firdaws_first_grade.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('first grade teaches letters with movements and waqf signs',
      (tester) async {
    await tester.view.setPhysicalSize(const Size(900, 1600));
    await tester.view.setDevicePixelRatio(1);
    await tester.pumpWidget(
      const MaterialApp(home: FirdawsFirstGradePage()),
    );
    await tester.pumpAndSettle();

    expect(find.text('الصف الأول: التهجّي والحركات'), findsOneWidget);
    expect(find.text('الألف والهمزة'), findsOneWidget);
    expect(find.text('الباء'), findsOneWidget);
    expect(find.text('الياء'), findsOneWidget);
    expect(find.text('بَ'), findsOneWidget);
    expect(find.text('بِ'), findsOneWidget);
    expect(find.text('بُ'), findsOneWidget);
    expect(find.text('بْ'), findsOneWidget);

    await tester.tap(find.text('الكسرة').first);
    await tester.pumpAndSettle();
    expect(find.text('بِ'), findsOneWidget);
    expect(find.text('بَ'), findsNothing);

    await tester.ensureVisible(find.text('الوقف اللازم'));
    await tester.pumpAndSettle();
    expect(find.text('الوقف اللازم'), findsOneWidget);

    await tester.ensureVisible(find.text('تعانق الوقف'));
    await tester.pumpAndSettle();
    expect(find.text('تعانق الوقف'), findsOneWidget);
    expect(find.text('السكتة'), findsOneWidget);

    await tester.ensureVisible(find.text('علامة السجدة ۩'));
    await tester.pumpAndSettle();
    expect(find.text('علامة السجدة ۩'), findsOneWidget);

    tester.view.resetPhysicalSize();
    tester.view.resetDevicePixelRatio();
  });
}
