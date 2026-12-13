import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sana_alayat/firdaws_tajweed_rules.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('organized Tajweed curriculum exposes detailed rules by chapter',
      (tester) async {
    await tester.view.setPhysicalSize(const Size(900, 1600));
    await tester.view.setDevicePixelRatio(1);
    await tester.pumpWidget(
      const MaterialApp(home: FirdawsTajweedRulesPage()),
    );
    await tester.pumpAndSettle();

    expect(find.text('الصف الثالث: أحكام التجويد'), findsOneWidget);
    final noonChapter = find.text('١. أحكام النون الساكنة والتنوين');
    await tester.tap(noonChapter);
    await tester.pumpAndSettle();
    expect(find.text('الإظهار الحلقي'), findsOneWidget);
    expect(find.text('الإدغام بغنة'), findsOneWidget);
    expect(find.text('الإدغام بغير غنة'), findsOneWidget);
    expect(find.text('الإقلاب'), findsOneWidget);
    expect(find.text('الإخفاء الحقيقي'), findsOneWidget);

    final meemChapter = find.text('٢. أحكام الميم الساكنة');
    await tester.dragUntilVisible(
      meemChapter,
      find.byType(Scrollable).first,
      const Offset(0, -550),
      maxIteration: 20,
    );
    await tester.tap(meemChapter);
    await tester.pumpAndSettle();
    expect(find.text('الإخفاء الشفوي'), findsOneWidget);
    expect(find.text('الإدغام الشفوي'), findsOneWidget);
    expect(find.text('الإظهار الشفوي'), findsOneWidget);

    final maddChapter = find.text('٥. أحكام المدود');
    await tester.dragUntilVisible(
      maddChapter,
      find.byType(Scrollable).first,
      const Offset(0, -650),
      maxIteration: 20,
    );
    await tester.tap(maddChapter);
    await tester.pumpAndSettle();
    expect(find.text('المد الطبيعي الأصلي'), findsOneWidget);
    expect(find.text('المد الواجب المتصل'), findsOneWidget);
    expect(find.text('المد الجائز المنفصل'), findsOneWidget);
    expect(find.text('المد اللازم'), findsOneWidget);
    expect(find.text('مد الصلة الصغرى والكبرى'), findsOneWidget);

    final waqfChapter = find.text('٩. الوقف والابتداء');
    await tester.dragUntilVisible(
      waqfChapter,
      find.byType(Scrollable).first,
      const Offset(0, -650),
      maxIteration: 20,
    );
    await tester.tap(waqfChapter);
    await tester.pumpAndSettle();
    expect(find.text('الوقف التام'), findsOneWidget);
    expect(find.text('الوقف الكافي'), findsOneWidget);
    expect(find.text('الوقف الحسن'), findsOneWidget);
    expect(find.text('الوقف القبيح'), findsOneWidget);

    tester.view.resetPhysicalSize();
    tester.view.resetDevicePixelRatio();
  });
}
