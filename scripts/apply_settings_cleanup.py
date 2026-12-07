from pathlib import Path
p=Path('lib/main.dart')
s=p.read_text(encoding='utf-8')
old="""    final items = <(IconData, String, VoidCallback)>[
      (Icons.menu_book, 'فهرس السور والأجزاء والعلامات',
          () => push(context, IndexPage(open: open))),
      (Icons.rule, 'أحكام التجويد بالتفصيل',
          () => push(context, const TajweedPage())),
      (Icons.quiz_outlined, 'اختبر نفسك',
          () => push(context, const QuickQuestionsPage())),
"""
assert old in s
s=s.replace(old,"""    final items = <(IconData, String, VoidCallback)>[
""",1)
for block in [
"""      (Icons.search, 'البحث في القرآن',
          () => push(context, SearchPage(open: open))),
""",
"""      (Icons.edit_note_rounded, 'دفتر التدبر والملاحظات',
          () => push(context, const ReflectionNotebookPage())),
""",
"""      (Icons.headphones_rounded, 'استوديو الاستماع القرآني',
          () => push(context, const AudioStudioPage())),
""",
"""      (Icons.extension_rounded, 'تحدي اكتشاف الآية',
          () => push(context, const AyahChallengePage())),
""",
"""      (Icons.edit_note_rounded, 'دفتر التدبر الشخصي',
          () => push(context, const ReflectionNotebookPage())),
""",
]:
    assert block in s, block[:50]
    s=s.replace(block,'',1)
needle="""            onSettings: openSettings,
            onBookmark: toggleMark,
"""
replace="""            onSettings: openSettings,
            onIndex: () => push(context, IndexPage(open: (target, {focus}) {
              WidgetsBinding.instance.addPostFrameCallback((_) {
                if (mounted) Navigator.of(context).push(MaterialPageRoute(builder: (_) => Reader(target, focus: focus, showDone: widget.showDone)));
              });
            })),
            onSearch: () => push(context, SearchPage(open: (target, {focus}) {
              WidgetsBinding.instance.addPostFrameCallback((_) {
                if (mounted) Navigator.of(context).push(MaterialPageRoute(builder: (_) => Reader(target, focus: focus, showDone: widget.showDone)));
              });
            })),
            onBookmark: toggleMark,
"""
assert needle in s
s=s.replace(needle,replace,1)
needle="""                    const SizedBox(height: 18),
                    Align(
                      alignment: AlignmentDirectional.centerStart,
                      child: TextButton.icon(
                        onPressed: () => _openPage(1),
                        icon: const Icon(Icons.menu_book_rounded),
                        label: const Text('بدء ختمة جديدة'),
                      ),
                    ),
                    const SizedBox(height: 8),
"""
replace="""                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(child: Text('الختمات المكتملة: ' + arabicDigits(prefs.getInt('completed_khatmat') ?? 0), style: const TextStyle(fontWeight: FontWeight.w700))),
                        FilledButton.tonalIcon(
                          onPressed: () async {
                            final count = readCount;
                            if (count < _total) {
                              ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('أكمل الصفحات المتبقية أولاً: ' + arabicDigits(_total - count))));
                              return;
                            }
                            final next = (prefs.getInt('completed_khatmat') ?? 0) + 1;
                            await prefs.setInt('completed_khatmat', next);
                            resetKhatma();
                            if (mounted) setState(() {});
                            ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('مبارك! تم حفظ ختمة مكتملة وبدء ختمة جديدة')));
                          },
                          icon: const Icon(Icons.add),
                          label: const Text('إضافة ختمة جديدة'),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
"""
assert needle in s
s=s.replace(needle,replace,1)
p.write_text(s,encoding='utf-8')

p=Path('lib/widgets/mushaf_page.dart')
s=p.read_text(encoding='utf-8')
s=s.replace("""    required this.onSettings,
    this.onBookmark,
""","""    required this.onSettings,
    this.onIndex,
    this.onSearch,
    this.onBookmark,
""",1)
s=s.replace("""  final VoidCallback onSettings;
  final VoidCallback? onBookmark;
""","""  final VoidCallback onSettings;
  final VoidCallback? onIndex;
  final VoidCallback? onSearch;
  final VoidCallback? onBookmark;
""",1)
needle="""                Expanded(
                  flex: 1,
                  child: IconButton(
                    tooltip: 'إضافة علامة للصفحة — اضغط مطولاً لتغيير طريقة التقليب وحجم الخط',
"""
replace="""                Expanded(
                  flex: 1,
                  child: IconButton(
                    tooltip: 'الفهرس',
                    visualDensity: VisualDensity.compact,
                    icon: const Icon(Icons.menu_book_outlined, size: 24),
                    onPressed: widget.onIndex,
                  ),
                ),
                Expanded(
                  flex: 1,
                  child: IconButton(
                    tooltip: 'بحث',
                    visualDensity: VisualDensity.compact,
                    icon: const Icon(Icons.search, size: 25),
                    onPressed: widget.onSearch,
                  ),
                ),
                Expanded(
                  flex: 1,
                  child: IconButton(
                    tooltip: 'إضافة علامة للصفحة — اضغط مطولاً لتغيير طريقة التقليب وحجم الخط',
"""
assert needle in s
s=s.replace(needle,replace,1)
p.write_text(s,encoding='utf-8')
