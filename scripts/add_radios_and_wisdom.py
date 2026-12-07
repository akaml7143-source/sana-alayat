from pathlib import Path

main_path = Path('lib/main.dart')
pubspec_path = Path('pubspec.yaml')
source = main_path.read_text(encoding='utf-8')
pubspec = pubspec_path.read_text(encoding='utf-8')

old_import = "import 'dart:convert';\nimport 'dart:math' show min, Random;\n"
new_import = (
    "import 'dart:async';\n"
    "import 'dart:convert';\n"
    "import 'dart:math' show min, Random;\n\n"
    "import 'package:audio_service/audio_service.dart' show MediaItem;\n"
    "import 'package:just_audio/just_audio.dart';\n"
    "import 'package:just_audio_background/just_audio_background.dart';\n"
)
if source.count(old_import) != 1:
    raise SystemExit('Could not locate the Dart import section')
source = source.replace(old_import, new_import, 1)

old_globals = "late SharedPreferences prefs;\nfinal mode = ValueNotifier<String>('light'); // light | paper | dark\n"
new_globals = (
    "late SharedPreferences prefs;\n"
    "final AudioPlayer quranRadioPlayer = AudioPlayer();\n"
    "String? activeQuranRadioId;\n"
    "Timer? quranRadioSleepTimer;\n"
    "DateTime? quranRadioSleepDeadline;\n"
    "final mode = ValueNotifier<String>('light'); // light | paper | dark\n"
)
if source.count(old_globals) != 1:
    raise SystemExit('Could not locate the app global state section')
source = source.replace(old_globals, new_globals, 1)

old_main = """Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  prefs = await SharedPreferences.getInstance();
"""
new_main = """Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await JustAudioBackground.init(
    androidNotificationChannelId: 'com.sanaalayat.quran_radio.audio',
    androidNotificationChannelName: 'إذاعات القرآن الكريم',
    androidNotificationOngoing: true,
  );
  prefs = await SharedPreferences.getInstance();
"""
if source.count(old_main) != 1:
    raise SystemExit('Could not locate main() initialization')
source = source.replace(old_main, new_main, 1)

old_header_end = """                      ),
                      SizedBox(height: gap),
                      Expanded(
                        child: Column(
"""
new_header_end = """                      ),
                      SizedBox(height: 3 * scale),
                      Text(
                        '﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾',
                        textAlign: TextAlign.center,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          fontFamily: 'Amiri',
                          color: gold,
                          fontSize: 15 * scale,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      SizedBox(height: 2 * scale),
                      SizedBox(
                        height: 29 * scale,
                        child: OutlinedButton.icon(
                          onPressed: showWisdom,
                          icon: Icon(Icons.lightbulb_outline_rounded, size: 16 * scale),
                          label: Text('كلمات مفيدة', style: TextStyle(fontSize: 11 * scale, fontWeight: FontWeight.w800)),
                          style: OutlinedButton.styleFrom(
                            foregroundColor: foreground,
                            padding: EdgeInsets.symmetric(horizontal: 16 * scale),
                            visualDensity: VisualDensity.compact,
                            side: BorderSide(color: gold.withOpacity(0.85)),
                            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(22)),
                          ),
                        ),
                      ),
                      SizedBox(height: gap),
                      Expanded(
                        child: Column(
"""
if source.count(old_header_end) != 1:
    raise SystemExit('Could not locate the home header insertion point')
source = source.replace(old_header_end, new_header_end, 1)

audio_start = source.find('  Future<void> showAudioComingSoon() async {')
audio_end = source.find('  Future<void> showStudyOptions() async {', audio_start)
if audio_start < 0 or audio_end < 0:
    raise SystemExit('Could not locate the previous audio placeholder method')
new_audio = """  void showAudioComingSoon() {
    push(context, const QuranRadioPage());
  }

  Future<void> showWisdom() async {
    const prophetDhikr =
        'قال رسول الله (صلى الله عليه وآله): «مَن أُعطي لساناً ذاكراً فقد أُعطي خير الدنيا والآخرة». ';
    const prophetQuran =
        'قال رسول الله (صلى الله عليه وآله): «خياركم من تعلّم القرآن وعلّمه». ';
    const imamAli =
        'قال أمير المؤمنين (عليه السلام): اذكروا الله في كلّ مكان، فإنّه معكم، '
        'وقال (عليه السلام): أكثروا ذكر الله عزّ وجلّ إذا دخلتم الأسواق، '
        'وعند اشتغال الناس، فإنّه كفّارة للذنوب، وزيادة في الحسنات، ولا تكتبوا في الغافلين.';

    Widget section(String heading, String quote, String source) => Padding(
          padding: const EdgeInsets.only(bottom: 14),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(heading, style: const TextStyle(fontWeight: FontWeight.w900, color: teal, fontSize: 15)),
              const SizedBox(height: 6),
              Text(quote, textAlign: TextAlign.start, style: const TextStyle(fontSize: 14, height: 1.7)),
              const SizedBox(height: 5),
              Text(source, style: TextStyle(fontSize: 11, color: Theme.of(context).colorScheme.onSurfaceVariant, height: 1.5)),
            ],
          ),
        );

    await showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        icon: const Icon(Icons.lightbulb_outline_rounded, color: gold, size: 32),
        title: const Text('كلمات مفيدة'),
        content: SingleChildScrollView(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            mainAxisSize: MainAxisSize.min,
            children: [
              section('في ذكر الله', prophetDhikr, 'المصدر: الكافي، الشيخ الكليني، ج٢، ص٤٩٩.'),
              const Divider(),
              section('في تعلّم القرآن', prophetQuran, 'المصدر: وسائل الشيعة، الحرّ العاملي، ج٦، أبواب قراءة القرآن، ح٧٦٤١؛ نقلاً عن أمالي الطوسي، ج١، ص٣٦٧.'),
              const Divider(),
              section('من كلام الإمام علي (عليه السلام)', imamAli, 'المصدر المعتمد في التطبيق: الخصال؛ ونقله بحار الأنوار، ج٩٠، ص١٥٤.'),
            ],
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialogContext), child: const Text('إغلاق')),
        ],
      ),
    );
  }

"""
source = source[:audio_start] + new_audio + source[audio_end:]

if 'class QuranRadioPage extends StatefulWidget' in source:
    raise SystemExit('QuranRadioPage already exists; refusing to append a duplicate')
radio_widget = r'''

// ---------- إذاعات القرآن الكريم ----------
class _QuranRadioStation {
  const _QuranRadioStation({
    required this.id,
    required this.name,
    required this.description,
    required this.streamUrl,
  });

  final String id;
  final String name;
  final String description;
  final String streamUrl;
}

const List<_QuranRadioStation> _quranRadioStations = [
  _QuranRadioStation(
    id: 'alseraj_quran',
    name: 'إذاعة السراج للقرآن الكريم',
    description: 'العراق • تلاوات قرآنية على مدار الساعة',
    streamUrl: 'http://192.99.170.8:5550/stream',
  ),
  _QuranRadioStation(
    id: 'iran_radio_quran',
    name: 'إذاعة القرآن الكريم – إيران',
    description: 'إيران • إذاعة القرآن الكريم من راديو قرآن',
    streamUrl: 'https://s1cdn3.iranseda.ir/liveedge/radio-quran/playlist.m3u8',
  ),
];

class QuranRadioPage extends StatefulWidget {
  const QuranRadioPage({super.key});

  @override
  State<QuranRadioPage> createState() => _QuranRadioPageState();
}

class _QuranRadioPageState extends State<QuranRadioPage> {
  late String _selectedStationId;
  StreamSubscription<IcyMetadata?>? _metadataSubscription;
  String? _nowPlaying;
  String? _error;
  bool _loading = false;
  int? _sleepMinutes;

  _QuranRadioStation get _selectedStation => _quranRadioStations.firstWhere(
        (station) => station.id == _selectedStationId,
      );

  @override
  void initState() {
    super.initState();
    _selectedStationId = activeQuranRadioId ?? _quranRadioStations.first.id;
    _nowPlaying = quranRadioPlayer.icyMetadata?.info?.title;
    _sleepMinutes = quranRadioSleepDeadline == null
        ? null
        : quranRadioSleepDeadline!.difference(DateTime.now()).inMinutes + 1;
    _metadataSubscription = quranRadioPlayer.icyMetadataStream.listen((metadata) {
      if (!mounted) return;
      setState(() => _nowPlaying = metadata?.info?.title?.trim());
    });
  }

  @override
  void dispose() {
    _metadataSubscription?.cancel();
    super.dispose();
  }

  Future<void> _playStation(_QuranRadioStation station) async {
    setState(() {
      _selectedStationId = station.id;
      _loading = true;
      _error = null;
      _nowPlaying = null;
    });
    try {
      await quranRadioPlayer.setAudioSource(
        AudioSource.uri(
          Uri.parse(station.streamUrl),
          tag: MediaItem(
            id: station.id,
            album: 'إذاعات القرآن الكريم – القرآن صديقي',
            title: station.name,
          ),
        ),
      );
      activeQuranRadioId = station.id;
      if (mounted) setState(() => _loading = false);
      unawaited(quranRadioPlayer.play());
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _error = 'تعذّر الاتصال بالبث حالياً. تأكد من الإنترنت أو جرّب الإذاعة الأخرى.';
      });
    }
  }

  Future<void> _togglePlayback() async {
    if (quranRadioPlayer.playing) {
      await quranRadioPlayer.pause();
      return;
    }
    final hasSelectedSource = activeQuranRadioId == _selectedStationId &&
        quranRadioPlayer.processingState != ProcessingState.idle;
    if (hasSelectedSource) {
      unawaited(quranRadioPlayer.play());
    } else {
      await _playStation(_selectedStation);
    }
  }

  Future<void> _showSleepTimer() async {
    final minutes = await showModalBottomSheet<int>(
      context: context,
      showDragHandle: true,
      builder: (sheetContext) => SafeArea(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Padding(
              padding: EdgeInsets.fromLTRB(16, 4, 16, 10),
              child: Text('مؤقت إيقاف البث', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w900)),
            ),
            for (final value in [15, 30, 45, 60, 90])
              ListTile(
                leading: const Icon(Icons.timer_outlined),
                title: Text('إيقاف بعد $value دقيقة'),
                onTap: () => Navigator.pop(sheetContext, value),
              ),
            if (quranRadioSleepDeadline != null)
              ListTile(
                leading: const Icon(Icons.timer_off_outlined),
                title: const Text('إلغاء المؤقت الحالي'),
                onTap: () => Navigator.pop(sheetContext, 0),
              ),
            const SizedBox(height: 8),
          ],
        ),
      ),
    );
    if (minutes == null) return;
    quranRadioSleepTimer?.cancel();
    quranRadioSleepTimer = null;
    quranRadioSleepDeadline = null;
    if (minutes > 0) {
      quranRadioSleepDeadline = DateTime.now().add(Duration(minutes: minutes));
      quranRadioSleepTimer = Timer(Duration(minutes: minutes), () async {
        await quranRadioPlayer.stop();
        quranRadioSleepTimer = null;
        quranRadioSleepDeadline = null;
        if (mounted) setState(() => _sleepMinutes = null);
      });
    }
    if (mounted) setState(() => _sleepMinutes = minutes > 0 ? minutes : null);
  }

  @override
  Widget build(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;
    return Scaffold(
      appBar: AppBar(title: const Text('استماع القرآن الكريم')),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 28),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(18),
              child: Column(
                children: [
                  Icon(Icons.radio_rounded, size: 42, color: colorScheme.primary),
                  const SizedBox(height: 8),
                  const Text('إذاعات قرآنية مباشرة', style: TextStyle(fontSize: 19, fontWeight: FontWeight.w900)),
                  const SizedBox(height: 5),
                  Text('اختر إذاعة واستمع للتلاوات مباشرة، ويمكنك متابعة الاستماع عند الانتقال إلى تطبيق آخر.', textAlign: TextAlign.center, style: TextStyle(color: colorScheme.onSurfaceVariant, height: 1.5)),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          for (final station in _quranRadioStations)
            Card(
              clipBehavior: Clip.antiAlias,
              child: ListTile(
                leading: CircleAvatar(
                  backgroundColor: colorScheme.primaryContainer,
                  child: Icon(Icons.radio, color: colorScheme.onPrimaryContainer),
                ),
                title: Text(station.name, style: const TextStyle(fontWeight: FontWeight.w800)),
                subtitle: Text(station.description),
                trailing: Icon(
                  activeQuranRadioId == station.id && quranRadioPlayer.playing
                      ? Icons.equalizer_rounded
                      : Icons.play_circle_outline_rounded,
                  color: colorScheme.primary,
                  size: 28,
                ),
                selected: _selectedStationId == station.id,
                onTap: _loading ? null : () => _playStation(station),
              ),
            ),
          const SizedBox(height: 12),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(_selectedStation.name, textAlign: TextAlign.center, style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 16)),
                  const SizedBox(height: 6),
                  StreamBuilder<PlayerState>(
                    stream: quranRadioPlayer.playerStateStream,
                    initialData: quranRadioPlayer.playerState,
                    builder: (context, snapshot) {
                      final state = snapshot.data ?? quranRadioPlayer.playerState;
                      final isCurrent = activeQuranRadioId == _selectedStationId;
                      final status = _loading
                          ? 'جارٍ الاتصال بالإذاعة…'
                          : !isCurrent
                              ? 'اختر الإذاعة لبدء البث'
                              : state.processingState == ProcessingState.buffering || state.processingState == ProcessingState.loading
                                  ? 'جارٍ تحميل البث…'
                                  : state.playing
                                      ? 'البث يعمل الآن'
                                      : state.processingState == ProcessingState.completed
                                          ? 'انتهى البث'
                                          : 'البث متوقف مؤقتاً';
                      return Text(status, textAlign: TextAlign.center, style: TextStyle(color: colorScheme.onSurfaceVariant));
                    },
                  ),
                  const SizedBox(height: 8),
                  Text(
                    (_nowPlaying?.isNotEmpty ?? false)
                        ? 'المعلومات المباشرة: $_nowPlaying'
                        : 'اسم القارئ أو السورة يظهر هنا عندما يرسله مصدر البث.',
                    textAlign: TextAlign.center,
                    style: TextStyle(color: colorScheme.onSurfaceVariant, fontSize: 12, height: 1.4),
                  ),
                  if (_error != null) ...[
                    const SizedBox(height: 8),
                    Text(_error!, textAlign: TextAlign.center, style: const TextStyle(color: Colors.red)),
                  ],
                  const SizedBox(height: 12),
                  StreamBuilder<PlayerState>(
                    stream: quranRadioPlayer.playerStateStream,
                    initialData: quranRadioPlayer.playerState,
                    builder: (context, snapshot) {
                      final playing = (snapshot.data ?? quranRadioPlayer.playerState).playing;
                      return FilledButton.icon(
                        onPressed: _loading ? null : _togglePlayback,
                        icon: _loading
                            ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2))
                            : Icon(playing ? Icons.pause_rounded : Icons.play_arrow_rounded),
                        label: Text(_loading ? 'يرجى الانتظار' : playing ? 'إيقاف مؤقت' : 'تشغيل البث'),
                      );
                    },
                  ),
                  const SizedBox(height: 8),
                  OutlinedButton.icon(
                    onPressed: _showSleepTimer,
                    icon: const Icon(Icons.bedtime_outlined),
                    label: Text(_sleepMinutes == null ? 'مؤقت النوم' : 'إيقاف بعد $_sleepMinutes دقيقة'),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'ملاحظة: استمرار التشغيل بالخلفية يعتمد على اتصال الإنترنت وتوفر خادم الإذاعة. قد لا يرسل البث اسم القارئ أو السورة في كل الأوقات.',
            textAlign: TextAlign.center,
            style: TextStyle(color: colorScheme.onSurfaceVariant, fontSize: 11, height: 1.5),
          ),
        ],
      ),
    );
  }
}
'''
source = source.rstrip() + radio_widget + '\n'

if 'just_audio:' not in pubspec:
    anchor = '  wakelock_plus: ^1.2.8\n'
    if pubspec.count(anchor) != 1:
        raise SystemExit('Could not locate dependency insertion point in pubspec.yaml')
    pubspec = pubspec.replace(
        anchor,
        anchor +
        '  just_audio: ^0.10.6\n'
        '  just_audio_background: ^0.0.1-beta.17\n'
        '  audio_service: ^0.18.19\n',
        1,
    )

main_path.write_text(source, encoding='utf-8')
pubspec_path.write_text(pubspec, encoding='utf-8')
print('Added Quran radio page, two live station sources, background audio, sleep timer, metadata display, and Shia-sourced wisdom dialog.')
