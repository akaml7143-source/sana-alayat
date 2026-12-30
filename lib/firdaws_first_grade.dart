import 'package:flutter/material.dart';

const _ink = Color(0xFF123E50);
const _gold = Color(0xFFD8BD83);
const _paper = Color(0xFFFAF7EF);

class _PracticeLetter {
  const _PracticeLetter(
    this.name,
    this.glyph,
    this.fatha,
    this.kasra,
    this.damma,
    this.sukun,
    this.tip,
  );

  final String name;
  final String glyph;
  final String fatha;
  final String kasra;
  final String damma;
  final String sukun;
  final String tip;
}

const _practiceLetters = <_PracticeLetter>[
  _PracticeLetter('الألف والهمزة', 'ا', 'أَ', 'إِ', 'أُ', 'ءْ',
      'الألف المدية حرف مد، أما أَ وإِ وأُ فهي أمثلة لهمزة القطع على الألف.'),
  _PracticeLetter('الباء', 'ب', 'بَ', 'بِ', 'بُ', 'بْ', 'أطبق الشفتين ثم أطلقهما من غير إضافة حركة بعد السكون.'),
  _PracticeLetter('التاء', 'ت', 'تَ', 'تِ', 'تُ', 'تْ', 'طرف اللسان عند أصول الثنايا العليا.'),
  _PracticeLetter('الثاء', 'ث', 'ثَ', 'ثِ', 'ثُ', 'ثْ', 'يخرج طرف اللسان قليلاً عند أطراف الثنايا العليا.'),
  _PracticeLetter('الجيم', 'ج', 'جَ', 'جِ', 'جُ', 'جْ', 'حافظ على صوت الجيم العربية ولا تحوله إلى شين.'),
  _PracticeLetter('الحاء', 'ح', 'حَ', 'حِ', 'حُ', 'حْ', 'صوت حلقي مهموس، ولا يُستبدل بالهاء.'),
  _PracticeLetter('الخاء', 'خ', 'خَ', 'خِ', 'خُ', 'خْ', 'حرف مستعلٍ مفخم.'),
  _PracticeLetter('الدال', 'د', 'دَ', 'دِ', 'دُ', 'دْ', 'لا تضف فتحة بعد الدال الساكنة.'),
  _PracticeLetter('الذال', 'ذ', 'ذَ', 'ذِ', 'ذُ', 'ذْ', 'طرف اللسان مع أطراف الثنايا العليا.'),
  _PracticeLetter('الراء', 'ر', 'رَ', 'رِ', 'رُ', 'رْ', 'تجنب تكرير الراء أو اهتزازها زيادةً.'),
  _PracticeLetter('الزاي', 'ز', 'زَ', 'زِ', 'زُ', 'زْ', 'حافظ على صوت الزاي وصفيره ولا تقلبه سيناً.'),
  _PracticeLetter('السين', 'س', 'سَ', 'سِ', 'سُ', 'سْ', 'يستمر جريان النفس والصفير في السين.'),
  _PracticeLetter('الشين', 'ش', 'شَ', 'شِ', 'شُ', 'شْ', 'يظهر التفشي من غير مبالغة.'),
  _PracticeLetter('الصاد', 'ص', 'صَ', 'صِ', 'صُ', 'صْ', 'حرف مستعلٍ مطبق مفخم.'),
  _PracticeLetter('الضاد', 'ض', 'ضَ', 'ضِ', 'ضُ', 'ضْ', 'تخرج من إحدى حافتي اللسان أو كلتيهما مع الأضراس العليا.'),
  _PracticeLetter('الطاء', 'ط', 'طَ', 'طِ', 'طُ', 'طْ', 'حرف مستعلٍ مطبق، وتظهر قلقلته عند السكون دون حركة زائدة.'),
  _PracticeLetter('الظاء', 'ظ', 'ظَ', 'ظِ', 'ظُ', 'ظْ', 'طرف اللسان مع أطراف الأسنان، وهو حرف مفخم.'),
  _PracticeLetter('العين', 'ع', 'عَ', 'عِ', 'عُ', 'عْ', 'تخرج من وسط الحلق، ولا تحولها إلى همزة.'),
  _PracticeLetter('الغين', 'غ', 'غَ', 'غِ', 'غُ', 'غْ', 'تخرج من أدنى الحلق وهي من حروف الاستعلاء.'),
  _PracticeLetter('الفاء', 'ف', 'فَ', 'فِ', 'فُ', 'فْ', 'باطن الشفة السفلى مع أطراف الثنايا العليا.'),
  _PracticeLetter('القاف', 'ق', 'قَ', 'قِ', 'قُ', 'قْ', 'من أقصى اللسان، وهي مفخمة.'),
  _PracticeLetter('الكاف', 'ك', 'كَ', 'كِ', 'كُ', 'كْ', 'من أقصى اللسان أسفل من مخرج القاف قليلاً.'),
  _PracticeLetter('اللام', 'ل', 'لَ', 'لِ', 'لُ', 'لْ', 'لها أحكام خاصة في لام التعريف ولفظ الجلالة.'),
  _PracticeLetter('الميم', 'م', 'مَ', 'مِ', 'مُ', 'مْ', 'تخرج بانطباق الشفتين، وتصحبها الغنة في مواضعها.'),
  _PracticeLetter('النون', 'ن', 'نَ', 'نِ', 'نُ', 'نْ', 'لها مخرج من اللسان وغنة من الخيشوم.'),
  _PracticeLetter('الهاء', 'ه', 'هَ', 'هِ', 'هُ', 'هْ', 'حرف حلقي مهموس ورقيق.'),
  _PracticeLetter('الواو', 'و', 'وَ', 'وِ', 'وُ', 'وْ', 'الواو الساكنة بعد فتح حرف لين، والواو المدية يسبقها ضم.'),
  _PracticeLetter('الياء', 'ي', 'يَ', 'يِ', 'يُ', 'يْ', 'الياء الساكنة بعد فتح حرف لين، والياء المدية يسبقها كسر.'),
];

class _WaqfMark {
  const _WaqfMark(this.sign, this.name, this.meaning, this.note);
  final String sign;
  final String name;
  final String meaning;
  final String note;
}

const _waqfMarks = <_WaqfMark>[
  _WaqfMark('م', 'الوقف اللازم',
      'يُوقف عند العلامة في اصطلاح الضبط؛ لأن وصل الكلام قد يوهم معنى غير المراد.',
      'وصفه باللزوم اصطلاحي في علم الوقف، وليس حكماً فقهياً مستقلاً.'),
  _WaqfMark('لا', 'لا تقف',
      'علامة تدل على أن الوصل أولى، وأن الوقف في هذا الموضع يقطع المعنى عما يتم به.',
      'إن اضطر القارئ لانقطاع النفس، فليحسن الابتداء بما يستقيم به المعنى.'),
  _WaqfMark('ج', 'الوقف الجائز',
      'يجوز الوقف ويجوز الوصل، ولا ترجيح لأحدهما في أصل العلامة.',
      'يراعى تمام المعنى وسياق الآية.'),
  _WaqfMark('صلى', 'الوصل أولى',
      'يجوز الوقف، لكن وصل القراءة بما بعدها أولى.',
      'لا تعني منع الوقف منعاً مطلقاً.'),
  _WaqfMark('قلى', 'الوقف أولى',
      'يجوز الوصل، لكن الوقف على الكلمة أولى.',
      'بعد الوقف يبدأ القارئ بما يتصل بالمعنى.'),
  _WaqfMark('ۛ ۛ', 'تعانق الوقف',
      'علامتان متقابلتان؛ يقف القارئ على أحد الموضعين ولا يجمع الوقف على الموضعين معاً.',
      'من أمثلته الموضع المعروف في الآية الثانية من سورة البقرة.'),
  _WaqfMark('س', 'السكتة',
      'قطع الصوت زمناً يسيراً من غير أخذ نفس، ثم متابعة القراءة.',
      'ليست وقفاً تاماً؛ مواضعها محددة في رواية حفص وضبط المصحف.'),
];

class FirdawsFirstGradePage extends StatefulWidget {
  const FirdawsFirstGradePage({super.key});

  @override
  State<FirdawsFirstGradePage> createState() => _FirdawsFirstGradePageState();
}

class _FirdawsFirstGradePageState extends State<FirdawsFirstGradePage> {
  String _movement = 'الكل';

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('الصف الأول: التهجّي والحركات'),
        backgroundColor: _ink,
        foregroundColor: Colors.white,
      ),
      body: Directionality(
        textDirection: TextDirection.rtl,
        child: ListView(
          padding: const EdgeInsets.all(14),
          children: [
            _introCard(),
            const SizedBox(height: 14),
            _sectionTitle('١. تعلّم الحروف حرفاً حرفاً'),
            const Text(
              'اختر الحركة لتتدرب على نطق كل حرف بها، أو اختر «الكل» لمشاهدة الحركات الأربع معاً.',
              style: TextStyle(height: 1.7, color: Colors.black87),
            ),
            const SizedBox(height: 9),
            _movementPicker(),
            const SizedBox(height: 10),
            LayoutBuilder(builder: (context, constraints) {
              final columns = constraints.maxWidth >= 760
                  ? 4
                  : constraints.maxWidth >= 480
                      ? 3
                      : 2;
              final width =
                  (constraints.maxWidth - (columns - 1) * 9) / columns;
              return Wrap(
                spacing: 9,
                runSpacing: 9,
                children: [
                  for (final item in _practiceLetters)
                    SizedBox(width: width, child: _letterCard(item)),
                ],
              );
            }),
            const SizedBox(height: 18),
            _sectionTitle('٢. افهم الحركات قبل التهجّي'),
            _lessonCard(
              'الفتحة َ',
              'تكون فوق الحرف، وصوتها قصير مثل: بَ، تَ، جَ.',
              'لا تمد الفتحة القصيرة؛ فالمد له حرف ومدّة مخصوصة.',
            ),
            _lessonCard(
              'الكسرة ِ',
              'تكون تحت الحرف، وصوتها قصير مثل: بِ، تِ، جِ.',
              'انطقها برفق من غير تحويلها إلى ياء مدية.',
            ),
            _lessonCard(
              'الضمة ُ',
              'تكون فوق الحرف، وصوتها قصير مثل: بُ، تُ، جُ.',
              'لا تحول الضمة القصيرة إلى واو مدية.',
            ),
            _lessonCard(
              'السكون ْ',
              'يدل على أن الحرف خالٍ من الحركة، مثل: أَبْ، مِنْ، قُلْ.',
              'انطق الحرف الساكن من غير إضافة فتحة أو كسرة أو ضمة بعده.',
            ),
            _lessonCard(
              'الشدة ّ',
              'تعني حرفين: الأول ساكن والثاني متحرك، مثل: رَبِّ، إِنَّ.',
              'أدِّ الحرف المشدد بوضوح، وتظهر الغنة في النون والميم المشددتين.',
            ),
            _lessonCard(
              'التنوين ً ٍ ٌ',
              'نون ساكنة زائدة في النطق لا في رسم الكلمة، ويأتي في آخر الاسم: كتابٌ، كتاباً، كتابٍ.',
              'للتنوين أحكام التجويد الأربعة عند ملاقاة الحروف: الإظهار والإدغام والإقلاب والإخفاء.',
            ),
            const SizedBox(height: 18),
            _sectionTitle('٣. التهجّي والمدّ'),
            _lessonCard(
              'مقاطع قصيرة',
              'بَ • بِ • بُ، ثم مَ • مِ • مُ، ثم نَ • نِ • نُ.',
              'اقرأ الحركة قصيرة مستقلة، ولا تخلطها بحروف المد.',
            ),
            _lessonCard(
              'حروف المد',
              'الألف الساكنة بعد فتح: بَا، والواو الساكنة بعد ضم: بُو، والياء الساكنة بعد كسر: بِي.',
              'المد الطبيعي مقداره حركتان في رواية حفص، ما لم يأت سبب لمدّ زائد.',
            ),
            _lessonCard(
              'اللام الشمسية والقمرية',
              'قمرية: الْقَمَرُ؛ تظهر اللام. شمسية: الشَّمْسُ؛ تدغم اللام في الحرف التالي.',
              'الحروف الشمسية مجموعة في أوائل كلمات هذا البيت: طب ثم صل رحماً تفز ضف ذا نعم، دع سوء ظن زر شريفاً للكرم.',
            ),
            const SizedBox(height: 18),
            _sectionTitle('٤. علامات الوقف في المصحف'),
            const Text(
              'هذه أشهر العلامات التي قد تراها في مصحف المدينة. اقرأ دليل علامات الضبط في نسختك؛ فقد تختلف بعض العلامات وطريقة عرضها بين طبعات المصاحف.',
              style: TextStyle(height: 1.7),
            ),
            const SizedBox(height: 9),
            for (final mark in _waqfMarks) _waqfCard(mark),
            _lessonCard(
              'علامة نهاية الآية ۝',
              'تدل على انتهاء الآية ورقمها، وليست من علامات ترجيح الوقف والوصل المذكورة أعلاه.',
              'الوقف على رؤوس الآي له أحكامه وآدابه، ثم يختار القارئ ابتداءً صحيحاً.',
            ),
            _lessonCard(
              'علامة السجدة ۩',
              'تدل على موضع سجود التلاوة، وليست علامة وقف.',
              'تعرّف على مواضع السجود وأحكامه في باب مستقل.',
            ),
            const SizedBox(height: 18),
            _sectionTitle('٥. تمرين يومي قصير'),
            _exerciseCard(),
            const SizedBox(height: 14),
            const Text(
              'تنبيه تعليمي: الكتابة تساعد على التمييز، لكن تصحيح مخارج الحروف ومقادير المد والغنة يكون بالسماع والتلقي من معلّم متقن.',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 12, height: 1.7, color: Colors.blueGrey),
            ),
          ],
        ),
      ),
    );
  }

  Widget _introCard() => Container(
        padding: const EdgeInsets.all(17),
        decoration: BoxDecoration(
          gradient: const LinearGradient(
            colors: [_ink, Color(0xFF245B63)],
            begin: Alignment.topRight,
            end: Alignment.bottomLeft,
          ),
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: _gold, width: 1.2),
        ),
        child: const Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text('من البداية إلى القراءة الصحيحة',
                style: TextStyle(
                    color: _gold, fontSize: 19, fontWeight: FontWeight.w900)),
            SizedBox(height: 7),
            Text(
              'ابدأ باسم الحرف وصوته، ثم تعلّم الفتحة والكسرة والضمة والسكون، وانتقل إلى الشدة والتنوين والمد، وبعدها تعرّف إلى علامات الوقف.',
              style: TextStyle(color: Colors.white, height: 1.8),
            ),
          ],
        ),
      );

  Widget _movementPicker() {
    const options = ['الكل', 'الفتحة', 'الكسرة', 'الضمة', 'السكون'];
    return Wrap(
      spacing: 7,
      runSpacing: 7,
      children: [
        for (final option in options)
          ChoiceChip(
            label: Text(option),
            selected: _movement == option,
            selectedColor: _gold,
            onSelected: (_) => setState(() => _movement = option),
          ),
      ],
    );
  }

  Widget _letterCard(_PracticeLetter item) {
    final forms = <(String, String)>[
      ('الفتحة', item.fatha),
      ('الكسرة', item.kasra),
      ('الضمة', item.damma),
      ('السكون', item.sukun),
    ];
    final visible = _movement == 'الكل'
        ? forms
        : forms.where((entry) => entry.$1 == _movement).toList();
    return Card(
      margin: EdgeInsets.zero,
      color: _paper,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(15),
        side: const BorderSide(color: Color(0xFFE5D9BD)),
      ),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 12),
        child: Column(
          children: [
            Text(item.glyph,
                style: const TextStyle(
                    fontSize: 31, color: _ink, fontWeight: FontWeight.w900)),
            Text(item.name,
                textAlign: TextAlign.center,
                style: const TextStyle(fontWeight: FontWeight.w800)),
            const Divider(height: 15),
            for (final form in visible)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 3),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Flexible(
                      child: Text(form.$1,
                          style: const TextStyle(
                              color: Colors.blueGrey, fontSize: 11)),
                    ),
                    Text(form.$2,
                        style: const TextStyle(
                            fontSize: 22,
                            color: _ink,
                            fontWeight: FontWeight.w900)),
                  ],
                ),
              ),
            const SizedBox(height: 5),
            ExpansionTile(
              tilePadding: EdgeInsets.zero,
              childrenPadding: EdgeInsets.zero,
              title: const Text('ملاحظة النطق',
                  style: TextStyle(fontSize: 11, color: _ink)),
              children: [
                Text(item.tip,
                    style: const TextStyle(fontSize: 11, height: 1.6)),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _waqfCard(_WaqfMark mark) => Card(
        margin: const EdgeInsets.only(bottom: 8),
        child: Padding(
          padding: const EdgeInsets.all(13),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                width: 57,
                padding: const EdgeInsets.symmetric(vertical: 9, horizontal: 4),
                decoration: BoxDecoration(
                  color: _paper,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: _gold),
                ),
                child: Text(mark.sign,
                    textAlign: TextAlign.center,
                    style: const TextStyle(
                        fontSize: 24, color: _ink, fontWeight: FontWeight.w900)),
              ),
              const SizedBox(width: 11),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Text(mark.name,
                        style: const TextStyle(
                            color: _ink, fontWeight: FontWeight.w900)),
                    const SizedBox(height: 4),
                    Text(mark.meaning, style: const TextStyle(height: 1.65)),
                    const SizedBox(height: 4),
                    Text(mark.note,
                        style: const TextStyle(
                            color: Colors.blueGrey,
                            fontSize: 11,
                            height: 1.55)),
                  ],
                ),
              ),
            ],
          ),
        ),
      );

  Widget _exerciseCard() => Card(
        color: _paper,
        child: Padding(
          padding: const EdgeInsets.all(15),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: const [
              Text('اقرأ ببطء ثم أعد القراءة:',
                  style: TextStyle(fontWeight: FontWeight.w900, color: _ink)),
              SizedBox(height: 8),
              Text('بَ بِ بُ بْ   •   تَ تِ تُ تْ   •   مَ مِ مُ مْ',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                      fontSize: 21, color: _ink, fontWeight: FontWeight.w900)),
              SizedBox(height: 8),
              Text('ثم اقرأ: أَنْعَمْتَ • قُلْ هُوَ اللَّهُ أَحَدٌ',
                  textAlign: TextAlign.center,
                  style: TextStyle(height: 1.8)),
              SizedBox(height: 5),
              Text(
                'حدّد الحرف الساكن، وميّز الحركة القصيرة من حرف المد، ولا تتعجل.',
                style: TextStyle(color: Colors.blueGrey, height: 1.6),
              ),
            ],
          ),
        ),
      );

  Widget _sectionTitle(String title) => Padding(
        padding: const EdgeInsets.only(bottom: 7),
        child: Text(title,
            style: const TextStyle(
                color: _ink, fontSize: 17, fontWeight: FontWeight.w900)),
      );

  Widget _lessonCard(String title, String body, String note) => Card(
        margin: const EdgeInsets.only(bottom: 8),
        child: Padding(
          padding: const EdgeInsets.all(13),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(title,
                  style: const TextStyle(
                      color: _ink, fontWeight: FontWeight.w900)),
              const SizedBox(height: 5),
              Text(body, style: const TextStyle(height: 1.7)),
              const SizedBox(height: 4),
              Text(note,
                  style: const TextStyle(
                      color: Colors.blueGrey, fontSize: 11, height: 1.6)),
            ],
          ),
        ),
      );
}
