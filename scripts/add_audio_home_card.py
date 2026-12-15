from pathlib import Path

path = Path('lib/main.dart')
s = path.read_text(encoding='utf-8')

marker = "  Future<void> showStreak() async {"
methods = r'''  Future<void> showAudioComingSoon() async {
    await showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        icon: const Icon(Icons.headphones_rounded, color: gold, size: 34),
        title: const Text('استماع القرآن الكريم'),
        content: const Text(
          'ميزة الاستماع قيد الإضافة.\\n\\n'
          'سيُضاف لاحقاً اختيار القرّاء، وتشغيل السور، وإذاعة قرآنية مباشرة.',
          textAlign: TextAlign.center,
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext),
            child: const Text('حسناً'),
          ),
        ],
      ),
    );
  }

  Future<void> showStudyOptions() async {
    await showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      builder: (sheetContext) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(18, 4, 18, 18),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text(
                'اختبر نفسك',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 12),
              ListTile(
                leading: const Icon(Icons.quiz_outlined),
                title: const Text('أسئلة في الأحكام والحفظ'),
                onTap: () {
                  Navigator.pop(sheetContext);
                  push(context, const QuickQuestionsPage());
                },
              ),
              ListTile(
                leading: const Icon(Icons.extension_rounded),
                title: const Text('تحدي اكتشاف الآية'),
                onTap: () {
                  Navigator.pop(sheetContext);
                  push(context, const AyahChallengePage());
                },
              ),
            ],
          ),
        ),
      ),
    );
  }

'''
if s.count(marker) != 1:
    raise SystemExit('Could not locate Home.showStreak insertion point')
if 'showAudioComingSoon' not in s:
    s = s.replace(marker, methods + marker, 1)

old_actions = '''        actions: [
          IconButton(
            tooltip: 'الإعدادات',
            onPressed: () => push(context, const SettingsPage()),
            icon: Icon(Icons.settings_outlined, color: foreground),
          ),
          const SizedBox(width: 5),
        ],'''
new_actions = '''        actions: [
          IconButton(
            tooltip: 'تغيير المظهر',
            onPressed: () => setMode(mode.value == 'dark' ? 'light' : 'dark'),
            icon: Icon(
              dark ? Icons.light_mode_outlined : Icons.dark_mode_outlined,
              color: foreground,
            ),
          ),
          IconButton(
            tooltip: 'الإعدادات',
            onPressed: () => push(context, const SettingsPage()),
            icon: Icon(Icons.settings_outlined, color: foreground),
          ),
          const SizedBox(width: 5),
        ],'''
if s.count(old_actions) != 1:
    raise SystemExit('Could not locate Home app bar actions')
s = s.replace(old_actions, new_actions, 1)

quiz_block = '''                  Expanded(
                    flex: 100,
                    child: _featureCard(
                      green,
                      Icons.quiz_outlined,
                      'اختبر نفسك',
                      'في أحكام التجويد ومعرفة السورة',
                      () => push(context, const QuickQuestionsPage()),
                      scale: scale,
                    ),
                  ),'''
challenge_block = '''                  Expanded(
                    flex: 100,
                    child: _featureCard(
                      green,
                      Icons.extension_rounded,
                      'تحدي اكتشاف الآية',
                      'اختبر ذاكرتك في معرفة الآيات',
                      () => push(context, const AyahChallengePage()),
                      scale: scale,
                    ),
                  ),'''
combined_block = '''                  Expanded(
                    flex: 100,
                    child: _featureCard(
                      green,
                      Icons.quiz_outlined,
                      'اختبر نفسك',
                      'في الأحكام والحفظ وتحدي اكتشاف الآية',
                      showStudyOptions,
                      scale: scale,
                    ),
                  ),'''
if s.count(quiz_block) != 1 or s.count(challenge_block) != 1:
    raise SystemExit('Could not locate the two existing study cards exactly once')
s = s.replace(quiz_block, combined_block, 1)
s = s.replace(challenge_block, '', 1)

tajweed_block = '''                  Expanded(
                    flex: 100,
                    child: _featureCard(
                      green,
                      Icons.graphic_eq_rounded,
                      'أحكام التلاوة والتجويد',
                      'تعلّم قواعد التلاوة بإتقان',
                      () => push(context, const TajweedPage()),
                      scale: scale,
                    ),
                  ),'''
audio_block = '''                  Expanded(
                    flex: 100,
                    child: _featureCard(
                      green,
                      Icons.headphones_rounded,
                      'استماع القرآن الكريم',
                      'القرّاء والإذاعة القرآنية — قريباً',
                      showAudioComingSoon,
                      scale: scale,
                    ),
                  ),
                  SizedBox(height: gap),
'''
if s.count(tajweed_block) != 1:
    raise SystemExit('Could not locate Tajweed card exactly once')
s = s.replace(tajweed_block, audio_block + tajweed_block, 1)

path.write_text(s, encoding='utf-8')
print('Applied audio card, preserved both study destinations, and added theme toggle.')
