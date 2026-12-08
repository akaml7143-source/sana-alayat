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



# ---------- شاشة اكتشف وإحصائيات الاستخدام والاستماع ----------
stats_patch = r'''
from pathlib import Path

path = Path("lib/main.dart")
s = path.read_text(encoding="utf-8")

old_home_verse = """'﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾',
                        textAlign:"""
new_home_title = """'كم مرة دخلت للقرآن؟',
                        textAlign:"""
if s.count(old_home_verse) != 1:
    raise SystemExit("Could not locate the home discover heading")
s = s.replace(old_home_verse, new_home_title, 1)

old_button = "label: Text('كلمات مفيدة', style:"
if s.count(old_button) != 1:
    raise SystemExit("Could not locate the home discover button label")
s = s.replace(old_button, "label: Text('اكتشف', style:", 1)

method_start = s.find("  Future<void> showWisdom() async {")
method_end = s.find("  Future<void> showStudyOptions() async {", method_start)
if method_start < 0 or method_end < 0:
    raise SystemExit("Could not locate the existing wisdom navigation method")
s = s[:method_start] + """  void showWisdom() {
    push(context, const QuranStatsPage());
  }

""" + s[method_end:]

main_anchor = "  prefs = await SharedPreferences.getInstance();"
if s.count(main_anchor) != 1:
    raise SystemExit("Could not locate SharedPreferences initialization")
s = s.replace(
    main_anchor,
    main_anchor + "\n  await QuranUsageStats.instance.initialize(prefs, quranRadioPlayer);",
    1,
)

if "class QuranStatsPage extends StatelessWidget" in s:
    raise SystemExit("QuranStatsPage already exists; refusing duplicate insertion")

stats_widgets = r"""

// ---------- إحصائيات التطبيق والاستماع ----------
class QuranUsageStats extends WidgetsBindingObserver {
  QuranUsageStats._();
  static final QuranUsageStats instance = QuranUsageStats._();

  SharedPreferences? _store;
  StreamSubscription<bool>? _playingSubscription;
  Timer? _ticker;
  bool _initialized = false;

  int _visits = 0;
  int _usageSeconds = 0;
  int _listeningSeconds = 0;
  int _listeningSessions = 0;
  Set<String> _days = <String>{};

  DateTime? _usageStartedAt;
  DateTime? _listeningStartedAt;
  DateTime _lastPersistAt = DateTime.now();

  final ValueNotifier<int> revision = ValueNotifier<int>(0);

  int get visits => _visits;
  int get daysUsed => _days.length;
  int get listeningSessions => _listeningSessions;

  int get usageSeconds {
    final active = _usageStartedAt == null
        ? 0
        : DateTime.now().difference(_usageStartedAt!).inSeconds;
    return _usageSeconds + active;
  }

  int get listeningSeconds {
    final active = _listeningStartedAt == null
        ? 0
        : DateTime.now().difference(_listeningStartedAt!).inSeconds;
    return _listeningSeconds + active;
  }

  String _todayKey() {
    final now = DateTime.now();
    return now.year.toString() + '-' +
        now.month.toString().padLeft(2, '0') + '-' +
        now.day.toString().padLeft(2, '0');
  }

  Future<void> initialize(SharedPreferences store, AudioPlayer player) async {
    if (_initialized) return;
    _initialized = true;
    _store = store;

    _visits = store.getInt('qpf_stats_visits') ?? 0;
    _usageSeconds = store.getInt('qpf_stats_usage_seconds') ?? 0;
    _listeningSeconds = store.getInt('qpf_stats_listening_seconds') ?? 0;
    _listeningSessions = store.getInt('qpf_stats_listening_sessions') ?? 0;
    _days = (store.getStringList('qpf_stats_days') ?? <String>[]).toSet();

    _visits++;
    _days.add(_todayKey());
    _usageStartedAt = DateTime.now();
    _lastPersistAt = DateTime.now();

    WidgetsBinding.instance.addObserver(this);
    _playingSubscription = player.playingStream.listen(_onPlayingChanged);
    if (player.playing) {
      _listeningStartedAt = DateTime.now();
      _listeningSessions++;
    }

    await _persist();
    _ticker = Timer.periodic(const Duration(seconds: 1), (_) {
      revision.value++;
      if (DateTime.now().difference(_lastPersistAt).inSeconds >= 10) {
        _flush();
      }
    });
  }

  void dispose() {
    _ticker?.cancel();
    _playingSubscription?.cancel();
    WidgetsBinding.instance.removeObserver(this);
    revision.dispose();
  }

  void _onPlayingChanged(bool playing) {
    final now = DateTime.now();
    if (playing && _listeningStartedAt == null) {
      _listeningStartedAt = now;
      _listeningSessions++;
    } else if (!playing && _listeningStartedAt != null) {
      _listeningSeconds += now.difference(_listeningStartedAt!).inSeconds;
      _listeningStartedAt = null;
    }
    _lastPersistAt = now;
    unawaited(_persist());
    revision.value++;
  }

  void _flush() {
    final now = DateTime.now();

    if (_usageStartedAt != null) {
      _usageSeconds += now.difference(_usageStartedAt!).inSeconds;
      _usageStartedAt = now;
    }
    if (_listeningStartedAt != null) {
      _listeningSeconds += now.difference(_listeningStartedAt!).inSeconds;
      _listeningStartedAt = now;
    }

    _lastPersistAt = now;
    unawaited(_persist());
    revision.value++;
  }

  Future<void> _persist() async {
    final store = _store;
    if (store == null) return;
    await store.setInt('qpf_stats_visits', _visits);
    await store.setInt('qpf_stats_usage_seconds', _usageSeconds);
    await store.setInt('qpf_stats_listening_seconds', _listeningSeconds);
    await store.setInt('qpf_stats_listening_sessions', _listeningSessions);
    await store.setStringList('qpf_stats_days', _days.toList()..sort());
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      if (_usageStartedAt == null) {
        _usageStartedAt = DateTime.now();
        _days.add(_todayKey());
        unawaited(_persist());
      }
      revision.value++;
      return;
    }

    if (state == AppLifecycleState.inactive ||
        state == AppLifecycleState.paused ||
        state == AppLifecycleState.hidden ||
        state == AppLifecycleState.detached) {
      _flush();
      _usageStartedAt = null;
      unawaited(_persist());
    }
  }
}

String _qpfArabicDigits(String value) => value.replaceAllMapped(
      RegExp(r'[0-9]'),
      (match) => '٠١٢٣٤٥٦٧٨٩'[int.parse(match[0]!)],
    );

String _qpfDuration(int seconds) {
  final safe = seconds < 0 ? 0 : seconds;
  final hours = (safe ~/ 3600).toString().padLeft(2, '0');
  final minutes = ((safe % 3600) ~/ 60).toString().padLeft(2, '0');
  final secs = (safe % 60).toString().padLeft(2, '0');
  return _qpfArabicDigits(hours + ':' + minutes + ':' + secs);
}

class _QuranStatTile extends StatelessWidget {
  const _QuranStatTile({
    required this.icon,
    required this.value,
    required this.label,
  });

  final IconData icon;
  final String value;
  final String label;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Container(
      decoration: BoxDecoration(
        color: scheme.primaryContainer.withOpacity(0.72),
        borderRadius: BorderRadius.circular(11),
      ),
      padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 6),
      child: Row(
        children: [
          Icon(icon, color: scheme.primary, size: 23),
          const SizedBox(width: 8),
          Expanded(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                FittedBox(
                  fit: BoxFit.scaleDown,
                  alignment: AlignmentDirectional.centerStart,
                  child: Text(
                    value,
                    maxLines: 1,
                    style: const TextStyle(
                      fontSize: 17,
                      fontWeight: FontWeight.w900,
                      fontFeatures: [FontFeature.tabularFigures()],
                    ),
                  ),
                ),
                Text(
                  label,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class QuranStatsPage extends StatelessWidget {
  const QuranStatsPage({super.key});

  Widget _contentCard(
    BuildContext context, {
    required String heading,
    required Widget content,
  }) {
    final scheme = Theme.of(context).colorScheme;
    return Container(
      width: double.infinity,
      margin: const EdgeInsets.only(bottom: 5),
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: scheme.surfaceContainerHighest.withOpacity(0.72),
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: scheme.outlineVariant.withOpacity(0.55)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            heading,
            textAlign: TextAlign.right,
            style: TextStyle(
              color: scheme.primary,
              fontSize: 14,
              fontWeight: FontWeight.w900,
            ),
          ),
          const SizedBox(height: 3),
          content,
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final stats = QuranUsageStats.instance;

    return Scaffold(
      appBar: AppBar(
        title: const SizedBox.shrink(),
        toolbarHeight: 40,
        elevation: 0,
      ),
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, constraints) {
            final content = SizedBox(
              width: constraints.maxWidth,
              child: ValueListenableBuilder<int>(
                valueListenable: stats.revision,
                builder: (context, _, __) {
                  return Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Padding(
                        padding: EdgeInsets.only(bottom: 6),
                        child: Text(
                          'هذا عدد دخولك للتطبيق',
                          textAlign: TextAlign.center,
                          style: TextStyle(fontSize: 17, fontWeight: FontWeight.w900),
                        ),
                      ),
                      GridView.count(
                        crossAxisCount: 3,
                        shrinkWrap: true,
                        physics: const NeverScrollableScrollPhysics(),
                        mainAxisSpacing: 5,
                        crossAxisSpacing: 5,
                        childAspectRatio: 1.12,
                        children: [
                          _QuranStatTile(
                            icon: Icons.login_rounded,
                            value: _qpfArabicDigits(stats.visits.toString()),
                            label: 'مرات الدخول',
                          ),
                          _QuranStatTile(
                            icon: Icons.calendar_month_rounded,
                            value: _qpfArabicDigits(stats.daysUsed.toString()),
                            label: 'أيام الاستخدام',
                          ),
                          _QuranStatTile(
                            icon: Icons.graphic_eq_rounded,
                            value: _qpfArabicDigits(stats.listeningSessions.toString()),
                            label: 'جلسات الاستماع',
                          ),
                        ],
                      ),
                      const SizedBox(height: 5),
                      GridView.count(
                        crossAxisCount: 2,
                        shrinkWrap: true,
                        physics: const NeverScrollableScrollPhysics(),
                        mainAxisSpacing: 5,
                        crossAxisSpacing: 5,
                        childAspectRatio: 2.05,
                        children: [
                          _QuranStatTile(
                            icon: Icons.timer_outlined,
                            value: _qpfDuration(stats.usageSeconds),
                            label: 'وقت الاستخدام',
                          ),
                          _QuranStatTile(
                            icon: Icons.headphones_rounded,
                            value: _qpfDuration(stats.listeningSeconds),
                            label: 'وقت الاستماع',
                          ),
                        ],
                      ),
                      _contentCard(
                        context,
                        heading: 'قال الله تعالى (عزّ وجل) في محكم كتابه الكريم',
                        content: const Column(
                          children: [
                            Text(
                              '﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾',
                              textAlign: TextAlign.center,
                              style: TextStyle(fontFamily: 'Amiri', fontSize: 17, height: 1.35),
                            ),
                            Text('الرعد: ٢٨', style: TextStyle(fontSize: 10)),
                          ],
                        ),
                      ),
                      _contentCard(
                        context,
                        heading: 'من أقوال الرسول الأكرم (صلى الله عليه وآله)',
                        content: const Column(
                          children: [
                            Text(
                              'قال رسول الله (صلى الله عليه وآله): «مَن أُعطي لساناً ذاكراً فقد أُعطي خير الدنيا والآخرة».',
                              textAlign: TextAlign.right,
                              style: TextStyle(fontFamily: 'Amiri', fontSize: 12.5, height: 1.4),
                            ),
                            Text(
                              'المصدر: الكافي، الشيخ الكليني، ج٢، ص٤٩٩.',
                              textAlign: TextAlign.right,
                              style: TextStyle(fontSize: 9.5),
                            ),
                          ],
                        ),
                      ),
                      _contentCard(
                        context,
                        heading: 'من أقوال الإمام علي (عليه السلام)',
                        content: const Column(
                          children: [
                            Text(
                              'اذكروا الله في كلّ مكان، فإنّه معكم، وقال (عليه السلام): أكثروا ذكر الله عزّ وجلّ إذا دخلتم الأسواق، وعند اشتغال الناس، فإنّه كفّارة للذنوب، وزيادة في الحسنات، ولا تكتبوا في الغافلين.',
                              textAlign: TextAlign.right,
                              style: TextStyle(fontFamily: 'Amiri', fontSize: 12.5, height: 1.4),
                            ),
                            Text(
                              'المصدر: الخصال؛ ونقله بحار الأنوار، ج٩٠، ص١٥٤.',
                              textAlign: TextAlign.right,
                              style: TextStyle(fontSize: 9.5),
                            ),
                          ],
                        ),
                      ),
                    ],
                  );
                },
              ),
            );

            // Scale the complete layout to the available screen height;
            // this page intentionally has no scrolling.
            return Center(
              child: FittedBox(
                fit: BoxFit.scaleDown,
                alignment: Alignment.topCenter,
                child: content,
              ),
            );
          },
        ),
      ),
    );
  }
}
"""

s = s.rstrip() + "\n\n" + stats_widgets + "\n"
path.write_text(s, encoding="utf-8")
print("Added the Discover screen, persistent app-use and background-listening counters, and compact no-scroll statistics layout.")
'''

exec(stats_patch)


# ---------- التصميم النهائي المعتمد: خانة الإحصائيات أسفل الرئيسية ----------
from pathlib import Path

design_path = Path("lib/main.dart")
design_source = design_path.read_text(encoding="utf-8")

# Remove the obsolete discover prompt that was placed below the app title.
old_top_discover = """                      SizedBox(height: 3 * scale),
                      Text(
                        'كم مرة دخلت للقرآن؟',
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
                          label: Text('اكتشف', style: TextStyle(fontSize: 11 * scale, fontWeight: FontWeight.w800)),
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
"""
if design_source.count(old_top_discover) != 1:
    raise SystemExit("Could not uniquely locate the old top discover prompt")
design_source = design_source.replace(
    old_top_discover,
    "                      SizedBox(height: gap),\n",
    1,
)

# The lower home card now contains only the new heading and entry button.
home_panel_start = design_source.find(
    "                            Expanded(\n                              flex: 155,"
)
if home_panel_start < 0:
    raise SystemExit("Could not locate the current lower home panel")
home_panel_end_marker = (
    "                            ),\n"
    "                          ],\n"
    "                        ),\n"
    "                      ),"
)
home_panel_end = design_source.find(home_panel_end_marker, home_panel_start)
if home_panel_end < 0:
    raise SystemExit("Could not locate the end of the current lower home panel")

new_home_panel = """                            Expanded(
                              flex: 100,
                              child: _homeCard(
                                onTap: showWisdom,
                                color: const Color(0xFF0A6A61),
                                child: Container(
                                  width: double.infinity,
                                  decoration: BoxDecoration(
                                    border: Border.all(color: gold.withOpacity(0.95), width: 1.3),
                                    borderRadius: BorderRadius.circular(14),
                                  ),
                                  padding: EdgeInsets.symmetric(horizontal: 12 * scale, vertical: 7 * scale),
                                  child: Column(
                                    mainAxisAlignment: MainAxisAlignment.center,
                                    children: [
                                      Text(
                                        'هل تعلم كم مرة دخلت للتطبيق؟',
                                        textAlign: TextAlign.center,
                                        maxLines: 2,
                                        overflow: TextOverflow.ellipsis,
                                        style: TextStyle(
                                          color: Colors.white,
                                          fontFamily: 'Amiri',
                                          fontSize: 17 * scale,
                                          fontWeight: FontWeight.w900,
                                        ),
                                      ),
                                      SizedBox(height: 7 * scale),
                                      SizedBox(
                                        width: 220 * scale,
                                        child: _homeButton('ادخل لترى', showWisdom, scale),
                                      ),
                                    ],
                                  ),
                                ),
                              ),
                            ),
"""
# Keep the surrounding children-list closing tokens after the old Expanded.
design_source = (
    design_source[:home_panel_start]
    + new_home_panel
    + design_source[home_panel_end + len("                            ),\n"):]
)

# These values belonged only to the old home card; the sayings now live on the stats page.
obsolete_quote_start = design_source.find("    const imamQuote =\n", design_source.find("Widget build(BuildContext context)"))
if obsolete_quote_start >= 0:
    obsolete_quote_end = design_source.find("\n\n    return Scaffold(", obsolete_quote_start)
    if obsolete_quote_end < 0:
        raise SystemExit("Could not isolate the obsolete home quotation constants")
    design_source = design_source[:obsolete_quote_start] + design_source[obsolete_quote_end + 2:]

design_path.write_text(design_source, encoding="utf-8")

# App usage pauses only when the app actually leaves the foreground. The audio
# timer remains independent and continues while the background player is active.
old_lifecycle_pause = """    if (state == AppLifecycleState.inactive ||
        state == AppLifecycleState.paused ||
        state == AppLifecycleState.hidden ||
        state == AppLifecycleState.detached) {"""
new_lifecycle_pause = """    if (state == AppLifecycleState.paused ||
        state == AppLifecycleState.hidden ||
        state == AppLifecycleState.detached) {"""
if design_source.count(old_lifecycle_pause) != 1:
    raise SystemExit("Could not uniquely locate the app-usage lifecycle pause logic")
design_source = design_source.replace(old_lifecycle_pause, new_lifecycle_pause, 1)

# Replace the former compact statistics view with the approved emerald/gold design.
stats_class_start = design_source.find("class _QuranStatTile extends StatelessWidget {")
if stats_class_start < 0:
    raise SystemExit("Could not locate the existing statistics tile and page classes")

new_stats_page = r'''
class QuranStatsPage extends StatelessWidget {
  const QuranStatsPage({super.key});

  static const Color _pageBackground = Color(0xFFF5F5F0);
  static const Color _emerald = Color(0xFF087D70);
  static const Color _deepEmerald = Color(0xFF07564D);
  static const Color _gold = Color(0xFFDDB85F);
  static const Color _ivory = Color(0xFFFFF0CC);

  Widget _metricCard({
    required IconData icon,
    required String value,
    required String label,
  }) {
    return Expanded(
      child: Container(
        constraints: const BoxConstraints(minHeight: 82),
        padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 7),
        decoration: BoxDecoration(
          color: _deepEmerald,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: _gold.withOpacity(0.65), width: 1),
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, color: _gold, size: 23),
            const SizedBox(height: 3),
            FittedBox(
              fit: BoxFit.scaleDown,
              child: Text(
                value,
                maxLines: 1,
                style: const TextStyle(
                  color: _ivory,
                  fontSize: 20,
                  fontWeight: FontWeight.w900,
                ),
              ),
            ),
            const SizedBox(height: 2),
            Text(
              label,
              textAlign: TextAlign.center,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(
                color: _ivory,
                fontSize: 10.5,
                fontWeight: FontWeight.w700,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _contentCard({
    required String heading,
    required Widget content,
  }) {
    return Container(
      width: double.infinity,
      margin: const EdgeInsets.only(top: 7),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
      decoration: BoxDecoration(
        color: _emerald,
        borderRadius: BorderRadius.circular(15),
        border: Border.all(color: _gold, width: 1.1),
        boxShadow: const [
          BoxShadow(
            color: Color(0x140B2E2A),
            blurRadius: 5,
            offset: Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            heading,
            textAlign: TextAlign.center,
            style: const TextStyle(
              color: _gold,
              fontSize: 13,
              fontWeight: FontWeight.w900,
            ),
          ),
          const SizedBox(height: 5),
          content,
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final stats = QuranUsageStats.instance;

    return Scaffold(
      backgroundColor: _pageBackground,
      appBar: AppBar(
        backgroundColor: _pageBackground,
        foregroundColor: _deepEmerald,
        centerTitle: true,
        toolbarHeight: 46,
        elevation: 0,
        title: const Text(
          'إحصائياتك القرآنية',
          style: TextStyle(fontSize: 17, fontWeight: FontWeight.w900),
        ),
      ),
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, constraints) {
            final content = SizedBox(
              width: constraints.maxWidth,
              child: Padding(
                padding: const EdgeInsets.fromLTRB(10, 3, 10, 8),
                child: ValueListenableBuilder<int>(
                  valueListenable: stats.revision,
                  builder: (context, _, __) {
                    return Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Container(
                          width: double.infinity,
                          padding: const EdgeInsets.all(10),
                          decoration: BoxDecoration(
                            color: _emerald,
                            borderRadius: BorderRadius.circular(17),
                            border: Border.all(color: _gold, width: 1.5),
                          ),
                          child: Column(
                            children: [
                              const Text(
                                'هذا عدد دخولك للتطبيق',
                                textAlign: TextAlign.center,
                                style: TextStyle(
                                  color: _ivory,
                                  fontSize: 17,
                                  fontWeight: FontWeight.w900,
                                ),
                              ),
                              const SizedBox(height: 9),
                              Row(
                                children: [
                                  _metricCard(
                                    icon: Icons.login_rounded,
                                    value: _qpfArabicDigits(stats.visits.toString()),
                                    label: 'مرات الدخول',
                                  ),
                                  const SizedBox(width: 6),
                                  _metricCard(
                                    icon: Icons.calendar_month_rounded,
                                    value: _qpfArabicDigits(stats.daysUsed.toString()),
                                    label: 'أيام الاستخدام',
                                  ),
                                  const SizedBox(width: 6),
                                  _metricCard(
                                    icon: Icons.headphones_rounded,
                                    value: _qpfArabicDigits(stats.listeningSessions.toString()),
                                    label: 'جلسات الاستماع',
                                  ),
                                ],
                              ),
                              const SizedBox(height: 7),
                              Row(
                                children: [
                                  _metricCard(
                                    icon: Icons.timer_outlined,
                                    value: _qpfDuration(stats.usageSeconds),
                                    label: 'وقت الاستخدام',
                                  ),
                                  const SizedBox(width: 7),
                                  _metricCard(
                                    icon: Icons.graphic_eq_rounded,
                                    value: _qpfDuration(stats.listeningSeconds),
                                    label: 'وقت الاستماع',
                                  ),
                                ],
                              ),
                            ],
                          ),
                        ),
                        _contentCard(
                          heading: 'قال الله تعالى (عزّ وجل) في محكم كتابه الكريم',
                          content: const Column(
                            children: [
                              Text(
                                '﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾',
                                textAlign: TextAlign.center,
                                style: TextStyle(
                                  fontFamily: 'Amiri',
                                  color: _ivory,
                                  fontSize: 19,
                                  height: 1.45,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                              Text(
                                'الرعد: ٢٨',
                                textAlign: TextAlign.center,
                                style: TextStyle(color: _ivory, fontSize: 10),
                              ),
                            ],
                          ),
                        ),
                        _contentCard(
                          heading: 'من أقوال الرسول الأكرم (صلى الله عليه وآله)',
                          content: const Column(
                            children: [
                              Text(
                                '«مَن أُعطي لساناً ذاكراً فقد أُعطي خير الدنيا والآخرة»',
                                textAlign: TextAlign.center,
                                style: TextStyle(
                                  fontFamily: 'Amiri',
                                  color: _ivory,
                                  fontSize: 15,
                                  height: 1.5,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                              Text(
                                'الكافي – الشيخ الكليني – ج٢، ص٤٩٩',
                                textAlign: TextAlign.center,
                                style: TextStyle(color: _ivory, fontSize: 10),
                              ),
                            ],
                          ),
                        ),
                        _contentCard(
                          heading: 'من أقوال الإمام علي (عليه السلام)',
                          content: const Column(
                            children: [
                              Text(
                                '«اذكروا الله في كلّ مكان، فإنّه معكم، وقال (عليه السلام): أكثروا ذكر الله عزّ وجلّ إذا دخلتم الأسواق، وعند اشتغال الناس، فإنّه كفّارة للذنوب، وزيادة في الحسنات، ولا تكتبوا في الغافلين.»',
                                textAlign: TextAlign.center,
                                style: TextStyle(
                                  fontFamily: 'Amiri',
                                  color: _ivory,
                                  fontSize: 12.5,
                                  height: 1.5,
                                ),
                              ),
                              Text(
                                'الخصال؛ بحار الأنوار، ج٩٠، ص١٥٤',
                                textAlign: TextAlign.center,
                                style: TextStyle(color: _ivory, fontSize: 10),
                              ),
                            ],
                          ),
                        ),
                      ],
                    );
                  },
                ),
              ),
            );

            // This page is intentionally non-scrollable; scale its complete
            // contents to fit smaller phones while retaining every section.
            return Center(
              child: FittedBox(
                fit: BoxFit.scaleDown,
                alignment: Alignment.topCenter,
                child: content,
              ),
            );
          },
        ),
      ),
    );
  }
}
'''
design_source = design_source[:stats_class_start] + new_stats_page
design_path.write_text(design_source, encoding="utf-8")
print("Applied the approved lower-home discover card and emerald/gold statistics screen.")


# ---------- الهوية البصرية البترولية الملكية + روابط الإذاعات الرسمية ----------
from pathlib import Path

main_file = Path("lib/main.dart")
app = main_file.read_text(encoding="utf-8")
replacements = {
    "const teal = Color(0xFF0A7A73);": "const teal = Color(0xFF123E50);",
    "const gold = Color(0xFFD9B260);": "const gold = Color(0xFFDCC99B);",
    "0xFF0F1C1B": "0xFF0C2630",
    "0xFFF1F6F5": "0xFFF2F4F1",
    "0xFFF4ECD8": "0xFFF5F1E8",
    "0xFFF4F5EE": "0xFFF5F1E8",
    "0xFF14211F": "0xFF173D4B",
    "0xFF1A2B29": "0xFF1C5969",
    "0xFF0A6A61": "0xFF1C5969",
    "0xFFD9B260": "0xFFDCC99B",
    "0xFFDDB85F": "0xFFDCC99B",
    "0xFF087D70": "0xFF123E50",
    "0xFF07564D": "0xFF1C5969",
    "0xFFFFF0CC": "0xFFF5F1E8",
    "0xFFF5F5F0": "0xFFF5F1E8",
    "0xFF0B2E2A": "0xFF123E50",
    "0xFF174E43": "0xFF1C5969",
    "0xFFE2C77F": "0xFFDCC99B",
    "0xFFF7E8C0": "0xFFF5F1E8",
    "0xFFE5D8B5": "0xFFE8E0CC",
    "0xFFD9C99E": "0xFFE8E0CC",
}
for old, new in replacements.items():
    app = app.replace(old, new)

old_tajweed_card = """                            Expanded(
                              flex: 100,
                              child: _homeCard(
                                onTap: () => push(context, const TajweedPage()),
                                child: Column(
                                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                                  children: [
                                    _homeFeatureHeading(Icons.graphic_eq_rounded, 'أحكام التلاوة والتجويد', 'تعلّم قواعد التلاوة بإتقان', scale),
                                    _homeButton('تعلم الأحكام', () => push(context, const TajweedPage()), scale),
                                  ],
                                ),
                              ),
                            ),"""
new_tajweed_card = """                            Expanded(
                              flex: 100,
                              child: _homeCard(
                                onTap: () => push(context, const FirdawsQuranSchoolPage()),
                                child: Column(
                                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                                  children: [
                                    _homeFeatureHeading(Icons.school_rounded, 'مدرسة الفردوس القرآنية', 'تعلّم التجويد في أربعة صفوف تفاعلية', scale),
                                    _homeButton('ادخل المدرسة', () => push(context, const FirdawsQuranSchoolPage()), scale),
                                  ],
                                ),
                              ),
                            ),"""
if app.count(old_tajweed_card) != 1:
    raise SystemExit("Could not uniquely locate the existing Tajweed home card")
app = app.replace(old_tajweed_card, new_tajweed_card, 1)

if "package:url_launcher/url_launcher.dart" not in app:
    app = app.replace(
        "import 'package:shared_preferences/shared_preferences.dart';",
        "import 'package:shared_preferences/shared_preferences.dart';\nimport 'package:url_launcher/url_launcher.dart';",
        1,
    )

radio_note = """          Text(
            'ملاحظة: استمرار التشغيل بالخلفية يعتمد على اتصال الإنترنت وتوفر خادم الإذاعة. قد لا يرسل البث اسم القارئ أو السورة في كل الأوقات.',"""
radio_section = r"""          const SizedBox(height: 16),
          const Padding(
            padding: EdgeInsets.symmetric(horizontal: 4),
            child: Text('إذاعات من مصادرها الرسمية', textAlign: TextAlign.right,
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.w900)),
          ),
          const SizedBox(height: 7),
          _officialStationCard(context,
            icon: Icons.mosque_rounded,
            name: 'إذاعة دار القرآن الكريم – العتبة الحسينية',
            subtitle: 'الموقع الرسمي لدار القرآن الكريم',
            url: 'https://www.dar-alquran.org/'),
          _officialStationCard(context,
            icon: Icons.radio_rounded,
            name: 'إذاعة الفرقان',
            subtitle: 'القناة الرسمية لإذاعة الفرقان – شبكة الإعلام العراقي',
            url: 'https://www.youtube.com/@إذاعةالفرقان-ن7م'),
          _officialStationCard(context,
            icon: Icons.radio_rounded,
            name: 'إذاعة الكفيل',
            subtitle: 'البث الرسمي • FM 95.3 في عدد من المحافظات',
            url: 'https://www.radio.alkafeel.net/'),
""" + radio_note
if app.count(radio_note) != 1:
    raise SystemExit("Could not locate the radio page footer for official station links")
app = app.replace(radio_note, radio_section, 1)

radio_class_anchor = "class QuranRadioPage extends StatefulWidget {"
official_helper = r'''
Widget _officialStationCard(
  BuildContext context, {
  required IconData icon,
  required String name,
  required String subtitle,
  required String url,
}) {
  final colors = Theme.of(context).colorScheme;
  return Card(
    margin: const EdgeInsets.only(bottom: 7),
    child: ListTile(
      leading: CircleAvatar(
        backgroundColor: colors.primaryContainer,
        child: Icon(icon, color: colors.onPrimaryContainer),
      ),
      title: Text(name, style: const TextStyle(fontWeight: FontWeight.w800)),
      subtitle: Text(subtitle),
      trailing: Icon(Icons.open_in_new_rounded, color: colors.primary),
      onTap: () async {
        final opened = await launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication);
        if (!opened && context.mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('تعذّر فتح الموقع الرسمي حالياً.')),
          );
        }
      },
    ),
  );
}

'''
if app.count(radio_class_anchor) != 1:
    raise SystemExit("Could not locate QuranRadioPage declaration")
app = app.replace(radio_class_anchor, official_helper + radio_class_anchor, 1)

main_file.write_text(app, encoding="utf-8")
pubspec_file = Path("pubspec.yaml")
pubspec = pubspec_file.read_text(encoding="utf-8")
if "  url_launcher:" not in pubspec:
    anchor = "  audio_service: ^0.18.19\n"
    if pubspec.count(anchor) != 1:
        raise SystemExit("Could not locate dependency insertion point for url_launcher")
    pubspec = pubspec.replace(anchor, anchor + "  url_launcher: ^6.3.2\n", 1)
pubspec_file.write_text(pubspec, encoding="utf-8")
print("Applied petrol/champagne theme and official radio station links.")

