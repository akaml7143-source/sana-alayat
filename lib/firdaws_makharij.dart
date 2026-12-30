import 'package:flutter/material.dart';

const _petrol = Color(0xFF123E50);
const _gold = Color(0xFFDCC99B);

class _Letter {
  const _Letter(this.glyph, this.name, this.sukun, this.makhraj, this.sifat, this.examples, this.tip);
  final String glyph, name, sukun, makhraj, sifat, examples, tip;
}

const _letters = <_Letter>[
  _Letter('ء','الهمزة','أَءْ','أقصى الحلق عند مخرج الوترين الصوتيين.','الجهر • الشدة • الاستفال • الانفتاح • الإصمات','أَنْعَمْتَ • سَأَلَ','الهمزة صوت محقق، ويُراعى وضوحها دون ضغط أو تكلّف.'),
  _Letter('ب','الباء','أَبْ','انطباق الشفتين انطباقاً محكماً ثم انفصالهما.','الجهر • الشدة • الاستفال • الانفتاح • الإذلاق • القلقلة عند السكون','بِسْمِ اللَّهِ • رَبِّ','أطبق الشفتين ثم أطلقهما بوضوح، ولا تُتبع الباء الساكنة بحركة.'),
  _Letter('ت','التاء','أَتْ','طرف اللسان مع أصول الثنايا العليا.','الهمس • الشدة • الاستفال • الانفتاح • الإصمات','أَنْتُمْ • تَابَ','يكون الاعتماد على طرف اللسان عند أصول الثنايا العليا.'),
  _Letter('ث','الثاء','أَثْ','طرف اللسان مع أطراف الثنايا العليا.','الهمس • الرخاوة • الاستفال • الانفتاح • الإصمات','ثَوَاباً • الْكَوْثَرَ','أخرج طرف اللسان قليلاً عند أطراف الثنايا العليا من غير مبالغة.'),
  _Letter('ج','الجيم','أَجْ','وسط اللسان مع ما يحاذيه من الحنك الأعلى.','الجهر • الشدة • الاستفال • الانفتاح • الإصمات • القلقلة عند السكون','جَعَلَ • الْجَنَّةُ','حافظ على صوت الجيم العربية ولا تحوّله إلى شين.'),
  _Letter('ح','الحاء','أَحْ','وسط الحلق.','الهمس • الرخاوة • الاستفال • الانفتاح • الإصمات','الْحَمْدُ • حَكِيمٌ','يخرج النفس مع الحاء من وسط الحلق دون تحويلها إلى هاء.'),
  _Letter('خ','الخاء','أَخْ','أدنى الحلق، أقربه إلى الفم.','الهمس • الرخاوة • الاستعلاء • الانفتاح • الإصمات','خَلَقَ • خَيْرٌ','الخاء مفخمة بالاستعلاء مع بقاء صوتها واضحاً.'),
  _Letter('د','الدال','أَدْ','طرف اللسان مع أصول الثنايا العليا.','الجهر • الشدة • الاستفال • الانفتاح • الإصمات • القلقلة عند السكون','قَدْ • دِينِ','لا تُزاد فتحة بعد الدال الساكنة.'),
  _Letter('ذ','الذال','أَذْ','طرف اللسان مع أطراف الثنايا العليا.','الجهر • الرخاوة • الاستفال • الانفتاح • الإصمات','ذَٰلِكَ • إِذَا','لا تستبدل الذال بالزاي أو الظاء.'),
  _Letter('ر','الراء','أَرْ','طرف اللسان قريباً من مخرج النون مع شيء من ظهره.','الجهر • التوسط • الاستفال • الانفتاح • الإذلاق • الانحراف • التكرير','رَبِّ • الرَّحْمَٰنِ','احذر تكرير الراء أو اهتزازها زيادةً عن طبيعتها.'),
  _Letter('ز','الزاي','أَزْ','طرف اللسان قريباً من الثنايا السفلى مع مرور الصوت بين الأسنان.','الجهر • الرخاوة • الاستفال • الانفتاح • الإذلاق • الصفير','زُلْزِلَتْ • زَكَرِيَّا','الزاي مجهورة، ويُحافظ على صفيرها دون قلبها سيناً.'),
  _Letter('س','السين','أَسْ','طرف اللسان قريباً من الثنايا السفلى.','الهمس • الرخاوة • الاستفال • الانفتاح • الإصمات • الصفير','السَّمَاءِ • سَمِيعٌ','يستمر جريان النفس والصفير في السين الساكنة.'),
  _Letter('ش','الشين','أَشْ','وسط اللسان مع الحنك الأعلى.','الهمس • الرخاوة • الاستفال • الانفتاح • الإصمات • التفشي','الشَّمْسِ • شَاءَ','يظهر التفشي من غير تحويل الشين إلى صوت آخر.'),
  _Letter('ص','الصاد','أَصْ','طرف اللسان قرب الثنايا السفلى مع الاستعلاء والإطباق.','الهمس • الرخاوة • الاستعلاء • الإطباق • الإصمات • الصفير','صِرَاطَ • صَبَرُوا','الصاد مفخمة مطبقة ولها صفير؛ لا تُرقق.'),
  _Letter('ض','الضاد','أَضْ','إحدى حافتي اللسان أو كلتاهما مع الأضراس العليا.','الجهر • الرخاوة • الاستعلاء • الإطباق • الإصمات • الاستطالة','الضَّالِّينَ • أَرْضِ','للضاد استطالة، ولا تُستبدل بالظاء أو الدال.'),
  _Letter('ط','الطاء','أَطْ','طرف اللسان مع أصول الثنايا العليا.','الجهر • الشدة • الاستعلاء • الإطباق • الإصمات • القلقلة عند السكون','طَيِّباً • طَغَىٰ','الطاء مفخمة مطبقة، وتظهر قلقلتها دون إضافة حركة.'),
  _Letter('ظ','الظاء','أَظْ','طرف اللسان مع أطراف الثنايا العليا.','الجهر • الرخاوة • الاستعلاء • الإطباق • الإصمات','ظَلَمُوا • عَظِيمٌ','تخرج من طرف اللسان مع أطراف الأسنان وهي مفخمة.'),
  _Letter('ع','العين','أَعْ','وسط الحلق.','الجهر • التوسط • الاستفال • الانفتاح • الإصمات','عَلِيمٌ • عَبْداً','العين من وسط الحلق، ولا تُحوّل إلى همزة أو ألف.'),
  _Letter('غ','الغين','أَغْ','أدنى الحلق، أقربه إلى الفم.','الجهر • الرخاوة • الاستعلاء • الانفتاح • الإصمات','غَفُورٌ • غَيْرِ','الغين مجهورة مفخمة مع المحافظة على مخرجها الحلقي.'),
  _Letter('ف','الفاء','أَفْ','بطن الشفة السفلى مع أطراف الثنايا العليا.','الهمس • الرخاوة • الاستفال • الانفتاح • الإذلاق','فَلَقِ • فَتْحاً','تلامس أطراف الأسنان العليا باطن الشفة السفلى برفق.'),
  _Letter('ق','القاف','أَقْ','أقصى اللسان مع ما يحاذيه من الحنك الأعلى.','الجهر • الشدة • الاستعلاء • الانفتاح • الإصمات • القلقلة عند السكون','قُلْ • الْقُرْآنُ','القاف من أقصى اللسان وهي مفخمة؛ لا تجعلها كافاً.'),
  _Letter('ك','الكاف','أَكْ','أقصى اللسان أسفل من مخرج القاف قليلاً إلى جهة الفم.','الهمس • الشدة • الاستفال • الانفتاح • الإصمات','كِتَابٌ • كَانَ','الكاف مرققة ومخرجها أمام مخرج القاف قليلاً.'),
  _Letter('ل','اللام','أَلْ','حافتا اللسان إلى طرفه مع لثة الأسنان العليا.','الجهر • التوسط • الاستفال • الانفتاح • الإذلاق • الانحراف','اللَّهُ • لَيْلَةِ','للام لفظ الجلالة أحكام خاصة في التفخيم والترقيق.'),
  _Letter('م','الميم','أَمْ','انطباق الشفتين، والغنة من الخيشوم.','الجهر • التوسط • الاستفال • الانفتاح • الإذلاق • الغنة','مَالِكِ • مُؤْمِنُونَ','تغلق الشفتان، وتظهر الغنة بحسب الحكم والموضع.'),
  _Letter('ن','النون','أَنْ','طرف اللسان مع لثة الثنايا العليا، والغنة من الخيشوم.','الجهر • التوسط • الاستفال • الانفتاح • الإذلاق • الانحراف • الغنة','نَعْبُدُ • النَّاسِ','للنون مخرج من اللسان وغنة من الخيشوم.'),
  _Letter('ه','الهاء','أَهْ','أقصى الحلق.','الهمس • الرخاوة • الاستفال • الانفتاح • الإصمات','هُدًى • هَٰذَا','الهاء مهموسة رقيقة وتخرج من أقصى الحلق.'),
  _Letter('و','الواو','أَوْ','الشفتان مع انضمامهما من غير انطباق كامل؛ والواو المدية من الجوف.','الجهر • الرخاوة • الاستفال • الانفتاح • الإصمات • اللين عند السكون بعد فتح','وَالضُّحَىٰ • يَقُولُ','أَوْ مثال للواو الساكنة بعد فتح وهي حرف لين؛ الواو المتحركة لها أداء مستقل.'),
  _Letter('ي','الياء','أَيْ','وسط اللسان مع الحنك الأعلى؛ والياء المدية من الجوف.','الجهر • الرخاوة • الاستفال • الانفتاح • الإصمات • اللين عند السكون بعد فتح','يَوْمِ • قِيلَ','أَيْ مثال للياء الساكنة بعد فتح وهي حرف لين؛ والياء المدية لها حكم الجوف.'),
];

class MakharijLettersPage extends StatelessWidget {
  const MakharijLettersPage({super.key});

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('مخارج الحروف وصفاتها')),
    body: ListView(
      padding: const EdgeInsets.all(14),
      children: [
        _infoCard('المنهج الشامل للحروف', 'اختر أي حرف لتتعرف على نموذجه الساكن، ومخرجه العام والخاص، وصفاته، وأمثلة قرآنية عليه. يعتمد الشرح المشهور عند جمهور علماء التجويد: خمسة مخارج عامة وسبعة عشر مخرجاً خاصاً.'),
        Card(child: Padding(padding: const EdgeInsets.all(13), child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: const [
          Text('طريقة معرفة المخرج', style: TextStyle(fontWeight: FontWeight.w900, color: _petrol)),
          SizedBox(height: 5),
          Text('يُسكن الحرف ويُسبق بهمزة متحركة، مثل: أَبْ، أَتْ، أَحْ؛ فيُلاحظ موضع انقطاع الصوت. المثال مكتوب للتدريب، ولا يغني عن سماع الأداء من معلّم متقن.', style: TextStyle(height: 1.7)),
        ]))),
        for (final item in _letters)
          Card(
            margin: const EdgeInsets.only(bottom: 7),
            child: ExpansionTile(
              leading: CircleAvatar(backgroundColor: _gold, child: Text(item.glyph, style: const TextStyle(color: _petrol, fontSize: 23, fontWeight: FontWeight.w900))),
              title: Text(item.name, style: const TextStyle(fontWeight: FontWeight.w900)),
              subtitle: Text('النموذج الساكن: ' + item.sukun),
              childrenPadding: const EdgeInsets.fromLTRB(15, 0, 15, 15),
              children: [
                _detail('النطق الساكن', item.sukun),
                _detail('المخرج', item.makhraj),
                _detail('الصفات', item.sifat),
                _detail('أمثلة قرآنية', item.examples),
                _detail('تنبيه أدائي', item.tip),
                const Row(children: [
                  Icon(Icons.volume_off_outlined, color: Colors.blueGrey),
                  SizedBox(width: 7),
                  Expanded(child: Text('التسجيل الصوتي المنفصل لهذا الحرف قيد المراجعة؛ لم نضع صوتاً غير موثّق على أنه نطق تجويدي.', style: TextStyle(fontSize: 11, color: Colors.blueGrey, height: 1.5))),
                ]),
              ],
            ),
          ),
        _infoCard('حروف المد', 'الألف المدية والواو المدية والياء المدية ليست أصواتاً صامتة مستقلة كالحروف الأخرى؛ تخرج من الجوف ويُراعى فيها المد الطبيعي ومقداره حركتان: قَالَ، يَقُولُ، قِيلَ.'),
        _infoCard('الغنة والخيشوم', 'الخيشوم مخرج الغنة المصاحبة للنون والميم في مواضعها، وليس حرفاً هجائياً إضافياً. تظهر الغنة بوضوح في النون والميم المشددتين بمقدار حركتين.'),
        const Padding(padding: EdgeInsets.all(8), child: Text('تنبيه علمي: هذه مادة مكتوبة للمراجعة. الأداء القرآني يؤخذ بالتلقي والمشافهة، ويجب اعتماد التسجيلات بعد مراجعتها من معلّم تجويد متقن.', textAlign: TextAlign.center, style: TextStyle(fontSize: 11, color: Colors.blueGrey, height: 1.6))),
      ],
    ),
  );
}

Widget _infoCard(String title, String body) => Card(
  color: const Color(0xFFF6F2E8),
  child: Padding(padding: const EdgeInsets.all(14), child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
    Text(title, style: const TextStyle(color: _petrol, fontWeight: FontWeight.w900, fontSize: 16)),
    const SizedBox(height: 6),
    Text(body, style: const TextStyle(color: Color(0xFF263238), height: 1.7)),
  ])),
);

Widget _detail(String title, String body) => Padding(
  padding: const EdgeInsets.only(bottom: 8),
  child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
    Text(title, style: const TextStyle(color: _petrol, fontWeight: FontWeight.w900, fontSize: 12)),
    const SizedBox(height: 3),
    Text(body, style: const TextStyle(height: 1.65)),
  ]),
);

class FirdawsInteractiveMapPage extends StatefulWidget {
  const FirdawsInteractiveMapPage({super.key});
  @override
  State<FirdawsInteractiveMapPage> createState() => _FirdawsInteractiveMapPageState();
}

class _FirdawsInteractiveMapPageState extends State<FirdawsInteractiveMapPage> {
  String _selected = 'اللسان';
  static const _zones = <String, (String, String, String)>{
    'الجوف': ('مخرج واحد','الألف والواو والياء المدية','مجرى الصوت في التجويف الداخلي للفم والحلق من غير اعتماد على جزء محدد من أعضاء النطق.'),
    'الحلق': ('ثلاثة مخارج','ء هـ • ع ح • غ خ','أقصى الحلق: الهمزة والهاء. وسط الحلق: العين والحاء. أدنى الحلق: الغين والخاء.'),
    'اللسان': ('عشرة مخارج','ق • ك • ج ش ي • ض • ل • ن • ر • ت د ط • ص ز س • ث ذ ظ','أكثر الحروف تخرج من اللسان، وتتوزع مخارجها بين أقصاه ووسطه وحافته وطرفه.'),
    'الشفتان': ('مخرجان','ف • ب م و','الفاء من بطن الشفة السفلى مع أطراف الثنايا العليا، والباء والميم والواو غير المدية من الشفتين.'),
    'الخيشوم': ('مخرج الغنة','غنة النون والميم','الغنة صوت يخرج من الخيشوم ويصاحب النون والميم في أحكامهما، وليست حرفاً هجائياً مستقلاً.'),
  };

  @override
  Widget build(BuildContext context) {
    final data = _zones[_selected]!;
    return Scaffold(
      appBar: AppBar(title: const Text('خريطة مخارج الحروف التفاعلية')),
      body: ListView(padding: const EdgeInsets.all(14), children: [
        _infoCard('اكتشف مواضع النطق', 'اضغط على موضع من الرسم أو على اسم المنطقة أسفله. ستظهر لك الحروف والمخرج وطريقة النطق. الخريطة التعليمية مبسطة ولا تغني عن التدريب مع معلّم.'),
        const SizedBox(height: 12),
        LayoutBuilder(builder: (context, constraints) {
          final w = constraints.maxWidth;
          return Container(
            height: 300,
            decoration: BoxDecoration(color: const Color(0xFFF8F5ED), borderRadius: BorderRadius.circular(18), border: Border.all(color: _gold, width: 1.5)),
            child: Stack(children: [
              Positioned.fill(child: CustomPaint(painter: _MouthPainter())),
              _point(w * .68, 43, 'الخيشوم'),
              _point(w * .73, 111, 'الحلق'),
              _point(w * .42, 165, 'اللسان'),
              _point(w * .14, 183, 'الشفتان'),
              _point(w * .34, 78, 'الجوف'),
              const Positioned(left: 8, right: 8, bottom: 7, child: Text('رسم جانبي مبسّط للفم والحلق والأنف', textAlign: TextAlign.center, style: TextStyle(color: _petrol, fontSize: 10))),
            ]),
          );
        }),
        const SizedBox(height: 12),
        Wrap(spacing: 7, runSpacing: 7, children: [
          for (final zone in _zones.keys)
            ChoiceChip(label: Text(zone), selected: _selected == zone, selectedColor: _gold, onSelected: (_) => setState(() => _selected = zone)),
        ]),
        const SizedBox(height: 12),
        Card(color: const Color(0xFFF6F2E8), child: Padding(padding: const EdgeInsets.all(16), child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Text(_selected, style: const TextStyle(fontSize: 21, color: _petrol, fontWeight: FontWeight.w900)),
          const SizedBox(height: 4),
          Text(data.$1, style: const TextStyle(color: Colors.blueGrey, fontWeight: FontWeight.w700)),
          const SizedBox(height: 8),
          const Text('الحروف', style: TextStyle(color: _petrol, fontWeight: FontWeight.w900)),
          Text(data.$2, style: const TextStyle(fontSize: 19, height: 1.7, fontWeight: FontWeight.w800)),
          const SizedBox(height: 8),
          Text(data.$3, style: const TextStyle(height: 1.8)),
        ]))),
        const SizedBox(height: 8),
        const Text('المخارج الخاصة السبعة عشر: الجوف (١)، الحلق (٣)، اللسان (١٠)، الشفتان (٢)، الخيشوم (١).', textAlign: TextAlign.center, style: TextStyle(fontSize: 11, color: Colors.blueGrey, height: 1.6)),
      ]),
    );
  }

  Widget _point(double left, double top, String zone) {
    final selected = _selected == zone;
    return Positioned(
      left: left,
      top: top,
      child: Material(
        color: selected ? _petrol : Colors.white,
        elevation: 2,
        shape: const CircleBorder(),
        child: InkWell(
          customBorder: const CircleBorder(),
          onTap: () => setState(() => _selected = zone),
          child: SizedBox(
            width: 49,
            height: 49,
            child: Center(
              child: Text(
                zone == 'الشفتان' ? 'شفاه' : zone,
                textAlign: TextAlign.center,
                style: TextStyle(
                  color: selected ? Colors.white : _petrol,
                  fontSize: 9,
                  fontWeight: FontWeight.w900,
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class _MouthPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final s = size.width / 360;
    final outline = Paint()..color = _petrol..style = PaintingStyle.stroke..strokeWidth = 3 * s;
    final fill = Paint()..color = const Color(0xFFE8DCC0);
    final cavity = Paint()..color = const Color(0xFFB9D2D2);
    final tongue = Paint()..color = const Color(0xFFC98C80);
    final head = Path()
      ..moveTo(size.width*.91,size.height*.15)..quadraticBezierTo(size.width*.63,-size.height*.04,size.width*.36,size.height*.12)
      ..quadraticBezierTo(size.width*.15,size.height*.19,size.width*.12,size.height*.40)
      ..quadraticBezierTo(size.width*.04,size.height*.48,size.width*.10,size.height*.56)
      ..quadraticBezierTo(size.width*.18,size.height*.62,size.width*.30,size.height*.58)
      ..quadraticBezierTo(size.width*.42,size.height*.69,size.width*.55,size.height*.67)
      ..quadraticBezierTo(size.width*.83,size.height*.76,size.width*.90,size.height*.46)..close();
    canvas.drawPath(head, fill); canvas.drawPath(head, outline);
    final mouth = Path()..moveTo(size.width*.17,size.height*.48)
      ..quadraticBezierTo(size.width*.36,size.height*.39,size.width*.59,size.height*.43)
      ..quadraticBezierTo(size.width*.70,size.height*.45,size.width*.78,size.height*.53)
      ..quadraticBezierTo(size.width*.61,size.height*.60,size.width*.40,size.height*.57)
      ..quadraticBezierTo(size.width*.26,size.height*.55,size.width*.17,size.height*.48)..close();
    canvas.drawPath(mouth,cavity); canvas.drawPath(mouth,outline);
    final tonguePath = Path()..moveTo(size.width*.19,size.height*.54)
      ..quadraticBezierTo(size.width*.40,size.height*.52,size.width*.58,size.height*.53)
      ..quadraticBezierTo(size.width*.50,size.height*.66,size.width*.29,size.height*.62)..close();
    canvas.drawPath(tonguePath,tongue);
    final lips = Paint()..color = const Color(0xFFB86F68)..strokeWidth = 5*s..strokeCap = StrokeCap.round;
    canvas.drawLine(Offset(size.width*.12,size.height*.49),Offset(size.width*.21,size.height*.49),lips);
    canvas.drawLine(Offset(size.width*.12,size.height*.54),Offset(size.width*.21,size.height*.54),lips);
    canvas.drawLine(Offset(size.width*.72,size.height*.34),Offset(size.width*.82,size.height*.34),outline);
  }
  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
