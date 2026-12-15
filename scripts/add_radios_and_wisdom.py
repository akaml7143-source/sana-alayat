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


# ---------- مدرسة الفردوس القرآنية: أربعة صفوف تفاعلية ----------
from pathlib import Path

main_file = Path("lib/main.dart")
app = main_file.read_text(encoding="utf-8")
if "class FirdawsQuranSchoolPage extends StatelessWidget" in app:
    raise SystemExit("Firdaws Quran School already exists; refusing duplicate insertion")

school_widgets = r'''

class _FirdawsClassInfo {
  const _FirdawsClassInfo(this.icon, this.title, this.subtitle);
  final IconData icon;
  final String title;
  final String subtitle;
}

class FirdawsQuranSchoolPage extends StatelessWidget {
  const FirdawsQuranSchoolPage({super.key});

  static const Color petrol = Color(0xFF123E50);
  static const Color petrolLight = Color(0xFF1C5969);
  static const Color champagne = Color(0xFFDCC99B);

  static const classes = <_FirdawsClassInfo>[
    _FirdawsClassInfo(Icons.menu_book_rounded, 'الصف الأول: دروس التجويد', 'من المبتدئ إلى المتقدم'),
    _FirdawsClassInfo(Icons.record_voice_over_rounded, 'الصف الثاني: مخارج الحروف وصفاتها', 'مخرج كل حرف وصفاته وأمثلة'),
    _FirdawsClassInfo(Icons.graphic_eq_rounded, 'الصف الثالث: أحكام النون الساكنة والتنوين', 'الإظهار والإدغام والإقلاب والإخفاء'),
    _FirdawsClassInfo(Icons.waves_rounded, 'الصف الرابع: أحكام المدود', 'المد الطبيعي والمد الفرعي'),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('مدرسة الفردوس القرآنية')),
      body: ListView(
        padding: const EdgeInsets.all(14),
        children: [
          Container(
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              gradient: const LinearGradient(colors: [petrol, petrolLight]),
              borderRadius: BorderRadius.circular(20),
              border: Border.all(color: champagne),
            ),
            child: const Column(children: [
              Icon(Icons.school_rounded, color: champagne, size: 42),
              SizedBox(height: 8),
              Text('مرحباً بك في مدرسة الفردوس القرآنية',
                textAlign: TextAlign.center,
                style: TextStyle(color: Colors.white, fontSize: 19, fontWeight: FontWeight.w900)),
              SizedBox(height: 6),
              Text('رحلة تعليمية متدرجة لفهم أحكام التلاوة وتحسين القراءة خطوةً بعد خطوة.',
                textAlign: TextAlign.center,
                style: TextStyle(color: Color(0xFFE8E0CC), height: 1.6)),
            ]),
          ),
          const SizedBox(height: 14),
          for (var i = 0; i < classes.length; i++)
            Card(
              color: petrolLight,
              margin: const EdgeInsets.only(bottom: 9),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(16),
                side: BorderSide(color: champagne.withOpacity(0.7)),
              ),
              child: ListTile(
                contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 7),
                leading: CircleAvatar(
                  backgroundColor: champagne,
                  child: Text((i + 1).toString(),
                    style: const TextStyle(color: petrol, fontWeight: FontWeight.w900)),
                ),
                title: Text(classes[i].title,
                  style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w900, fontSize: 13)),
                subtitle: Text(classes[i].subtitle,
                  style: const TextStyle(color: Color(0xFFE8E0CC), fontSize: 11)),
                trailing: Icon(classes[i].icon, color: champagne, size: 25),
                onTap: () => Navigator.push(context,
                  MaterialPageRoute(builder: (_) => FirdawsClassPage(classIndex: i))),
              ),
            ),
          const Text(
            'التعليم وفق رواية حفص عن عاصم. الوصف المكتوب يعين على الفهم، ولا يغني عن التلقي والمشافهة على معلّم متقن.',
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 11, height: 1.5),
          ),
        ],
      ),
    );
  }
}

class FirdawsClassPage extends StatelessWidget {
  const FirdawsClassPage({super.key, required this.classIndex});
  final int classIndex;

  static const titles = ['دروس التجويد', 'مخارج الحروف وصفاتها', 'أحكام النون الساكنة والتنوين', 'أحكام المدود'];

  Widget lesson(BuildContext context, String title, String explanation, String example) {
    final colors = Theme.of(context).colorScheme;
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: ExpansionTile(
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.w900)),
        childrenPadding: const EdgeInsets.fromLTRB(14, 0, 14, 14),
        children: [
          Align(alignment: Alignment.centerRight,
            child: Text(explanation, style: const TextStyle(height: 1.8))),
          const SizedBox(height: 8),
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(11),
            decoration: BoxDecoration(
              color: colors.primaryContainer.withOpacity(0.55),
              borderRadius: BorderRadius.circular(11),
            ),
            child: Text('مثال قرآني: ' + example, textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w800, height: 1.6)),
          ),
        ],
      ),
    );
  }

  Widget beginner(BuildContext context) => Column(children: [
    lesson(context, 'المستوى الأول: التأسيس',
      'معنى التجويد، وفضل التلاوة، وآداب القراءة، والاستعاذة والبسملة، والتعرف إلى الحركات والسكون والشدة والتنوين.',
      'بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ'),
    lesson(context, 'المستوى الثاني: أحكام الحروف',
      'التفريق بين الحروف المتقاربة، وفهم صفاتها اللازمة، والتدرب على النطق السليم دون تكلف.',
      'قُلْ هُوَ اللَّهُ أَحَدٌ'),
    lesson(context, 'المستوى الثالث: التطبيق',
      'تطبيق أحكام النون الساكنة والتنوين والميم الساكنة والقلقلة والمدود في آيات مختارة.',
      'مِنْ شَرِّ مَا خَلَقَ'),
    lesson(context, 'المستوى المتقدم: إتقان التلاوة',
      'جمع الأحكام في مقاطع متصلة، وملاحظة الوقف والابتداء، ومراجعة الأداء بالتلقي على معلّم متقن.',
      'وَرَتِّلِ الْقُرْآنَ تَرْتِيلًا'),
  ]);

  static const makharij = <String, String>{
    'ء':'أقصى الحلق','ه':'أقصى الحلق','ع':'وسط الحلق','ح':'وسط الحلق','غ':'أدنى الحلق','خ':'أدنى الحلق',
    'ق':'أقصى اللسان مع الحنك الأعلى','ك':'أقصى اللسان أسفل من مخرج القاف قليلاً',
    'ج':'وسط اللسان','ش':'وسط اللسان','ي':'وسط اللسان، والياء المدية من الجوف',
    'ض':'إحدى حافتي اللسان مع الأضراس العليا','ل':'حافتا اللسان إلى طرفه مع لثة الأسنان العليا',
    'ن':'طرف اللسان مع لثة الثنايا العليا','ر':'طرف اللسان قريباً من مخرج النون',
    'ط':'طرف اللسان مع أصول الثنايا العليا','د':'طرف اللسان مع أصول الثنايا العليا','ت':'طرف اللسان مع أصول الثنايا العليا',
    'ص':'طرف اللسان قرب الثنايا السفلى','ز':'طرف اللسان قرب الثنايا السفلى','س':'طرف اللسان قرب الثنايا السفلى',
    'ظ':'طرف اللسان مع أطراف الثنايا العليا','ذ':'طرف اللسان مع أطراف الثنايا العليا','ث':'طرف اللسان مع أطراف الثنايا العليا',
    'ف':'بطن الشفة السفلى مع أطراف الثنايا العليا','ب':'انطباق الشفتين','م':'انطباق الشفتين مع الغنة من الخيشوم',
    'و':'الشفتان، والواو المدية من الجوف','ا':'الجوف: الألف المدية',
  };
  static const hams = {'ف','ح','ث','ه','ش','خ','ص','س','ك','ت'};
  static const shidda = {'ء','ج','د','ق','ط','ب','ك','ت'};
  static const tawassut = {'ل','ن','ع','م','ر'};
  static const istila = {'خ','ص','ض','غ','ط','ق','ظ'};
  static const itbaq = {'ص','ض','ط','ظ'};
  static const idhlaq = {'ف','ر','م','ن','ل','ب'};
  static const qalqala = {'ق','ط','ب','ج','د'};

  String qualities(String letter) {
    final result = <String>[
      hams.contains(letter) ? 'الهمس' : 'الجهر',
      shidda.contains(letter) ? 'الشدة' : tawassut.contains(letter) ? 'التوسط' : 'الرخاوة',
      istila.contains(letter) ? 'الاستعلاء' : 'الاستفال',
      itbaq.contains(letter) ? 'الإطباق' : 'الانفتاح',
      idhlaq.contains(letter) ? 'الإذلاق' : 'الإصمات',
    ];
    if (qalqala.contains(letter)) result.add('القلقلة عند السكون');
    if ('سزص'.contains(letter)) result.add('الصفير');
    if (letter == 'ر') result.add('التكرير (يُحذر من المبالغة)');
    if (letter == 'ش') result.add('التفشي');
    if (letter == 'ض') result.add('الاستطالة');
    if ('لن'.contains(letter)) result.add('الانحراف');
    if ('من'.contains(letter)) result.add('الغنة');
    return result.join(' • ');
  }

  Widget lettersPage(BuildContext context) {
    final letters = makharij.keys.toList();
    return Column(children: [
      const Padding(
        padding: EdgeInsets.only(bottom: 8),
        child: Text(
          'اختر الحرف لعرض مخرجه وصفاته. أمثلة النطق الصوتية الفردية تحتاج إلى تسجيلات تعليمية معتمدة.',
          style: TextStyle(height: 1.6),
        ),
      ),
      for (final letter in letters)
        Card(
          margin: const EdgeInsets.only(bottom: 5),
          child: ExpansionTile(
            leading: CircleAvatar(
              backgroundColor: const Color(0xFFDCC99B),
              child: Text(letter, style: const TextStyle(color: Color(0xFF123E50), fontSize: 21, fontWeight: FontWeight.w900)),
            ),
            title: Text('حرف ' + letter, style: const TextStyle(fontWeight: FontWeight.w900)),
            subtitle: Text(makharij[letter]!),
            childrenPadding: const EdgeInsets.fromLTRB(14, 0, 14, 12),
            children: [
              Align(alignment: Alignment.centerRight,
                child: Text('الصفات: ' + qualities(letter), style: const TextStyle(height: 1.8))),
              const SizedBox(height: 5),
              const Align(alignment: Alignment.centerRight,
                child: Text('تدرّب على الحرف ضمن تلاوة واضحة مع مراعاة مخرجه وصفاته.')),
              const SizedBox(height: 5),
              const Align(alignment: Alignment.centerRight,
                child: Text('التسجيل الصوتي الفردي المعتمد لهذا الحرف سيضاف عند توفير عينة موثوقة.',
                  style: TextStyle(fontSize: 11, color: Colors.blueGrey))),
            ],
          ),
        ),
    ]);
  }

  Widget noonRules(BuildContext context) => Column(children: [
    lesson(context, '١. الإظهار الحلقي',
      'حروفه: ء، هـ، ع، ح، غ، خ. إذا جاء أحدها بعد النون الساكنة أو التنوين يُنطق صوت النون واضحاً من غير إدغام.',
      'مَنْ آمَنَ • مِنْ هَادٍ • عَلِيمٌ حَكِيمٌ'),
    lesson(context, '٢. الإدغام',
      'حروفه مجموعة في «يرملون». بغنة في ي، ن، م، و؛ وبغير غنة في ل، ر. ويكون عند التقاء النون الساكنة أو التنوين بالحرف في الكلمة التالية.',
      'مَنْ يَعْمَلْ • مِنْ رَبِّهِمْ • غَفُورٌ رَحِيمٌ'),
    lesson(context, '٣. الإقلاب',
      'حرفه الباء فقط؛ تُقلب النون الساكنة أو التنوين ميماً مخفاة مع الغنة عند الباء.',
      'مِنْ بَعْدِ • سَمِيعٌ بَصِيرٌ'),
    lesson(context, '٤. الإخفاء الحقيقي',
      'حروفه خمسة عشر حرفاً، وهي ما بقي بعد حروف الإظهار والإدغام والإقلاب. يكون النطق بين الإظهار والإدغام مع الغنة.',
      'مِنْ قَبْلُ • أَنْفُسَكُمْ • قَوْمًا طَاغِينَ'),
    lesson(context, 'تنبيه: الإظهار المطلق',
      'تُراعى أحكام الإظهار المطلق في الكلمات: الدنيا، بنيان، صنوان، قنوان؛ فلا تُدغم النون الساكنة فيها.',
      'الدُّنْيَا • بُنْيَانٌ'),
  ]);

  Widget maddRules(BuildContext context) => Column(children: [
    lesson(context, 'المد الطبيعي (الأصلي)',
      'لا تقوم ذات حرف المد إلا به، ولا يتوقف على همز أو سكون. مقداره حركتان. حروفه الألف والواو والياء بشروطها.',
      'قَالَ • يَقُولُ • قِيلَ'),
    lesson(context, 'المد الواجب المتصل',
      'أن يأتي الهمز بعد حرف المد في الكلمة نفسها. يمد أربعاً أو خمس حركات من طريق الشاطبية.',
      'جَاءَ • السَّمَاءِ'),
    lesson(context, 'المد الجائز المنفصل',
      'أن يأتي حرف المد في آخر كلمة والهمز في أول الكلمة التالية. يمد أربعاً أو خمس حركات من طريق الشاطبية.',
      'بِمَا أُنْزِلَ'),
    lesson(context, 'مد البدل',
      'أن تتقدم الهمزة على حرف المد في كلمة واحدة، ومقداره حركتان في رواية حفص من طريق الشاطبية.',
      'آمَنُوا • إِيمَانًا • أُوتُوا'),
    lesson(context, 'المد العارض للسكون',
      'أن يأتي بعد حرف المد حرف متحرك يسكن لأجل الوقف. يجوز مده حركتين أو أربعاً أو ستاً.',
      'الْعَالَمِينَ عند الوقف'),
    lesson(context, 'المد اللازم',
      'أن يأتي بعد حرف المد سكون أصلي ثابت وصلاً ووقفاً، ومقداره ست حركات.',
      'الضَّالِّينَ'),
    lesson(context, 'مد اللين',
      'واو أو ياء ساكنتان مفتوح ما قبلهما، وبعدهما سكون عارض للوقف. يجوز مده حركتين أو أربعاً أو ستاً عند الوقف.',
      'خَوْفٍ • الْبَيْتِ عند الوقف'),
  ]);

  @override
  Widget build(BuildContext context) {
    final Widget body = switch (classIndex) {
      0 => beginner(context),
      1 => lettersPage(context),
      2 => noonRules(context),
      _ => maddRules(context),
    };
    return Scaffold(
      appBar: AppBar(title: Text(titles[classIndex])),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(14, 12, 14, 26),
        children: [
          Container(
            padding: const EdgeInsets.all(12),
            margin: const EdgeInsets.only(bottom: 10),
            decoration: BoxDecoration(
              color: const Color(0xFF123E50),
              borderRadius: BorderRadius.circular(13),
              border: Border.all(color: const Color(0xFFDCC99B)),
            ),
            child: Text(
              'الصف ' + arabicDigits(classIndex + 1) + ' • ' + titles[classIndex],
              textAlign: TextAlign.center,
              style: const TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.w900),
            ),
          ),
          body,
          if (classIndex == 1)
            const Padding(
              padding: EdgeInsets.only(top: 6),
              child: Text(
                'ملاحظة: لم نضع صوتاً آلياً بديلاً عن التلاوة الصحيحة؛ ستُربط أمثلة صوتية مسجلة من مصدر تعليمي موثوق عند توفيرها.',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 11, color: Colors.blueGrey, height: 1.5),
              ),
            ),
        ],
      ),
    );
  }
}
'''
app = app.rstrip() + school_widgets + "\n"
main_file.write_text(app, encoding="utf-8")
print("Added Firdaws Quran School with four expandable interactive classes.")


# ---------- التعديلات النهائية: الهوية، الختمات، الاختبار، المدرسة، ومشغلات الإذاعات ----------
from pathlib import Path
_follow_path = Path("lib/main.dart")
_follow = _follow_path.read_text(encoding="utf-8")

def _replace_once(old, new, label):
    global _follow
    count = _follow.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one match, found {count}")
    _follow = _follow.replace(old, new, 1)

# ألوان الهوية في أقسام التطبيق، مع ترك واجهة المصحف وخلايا القلوب الحمراء كما هي.
_replace_once(
"""    ).copyWith(surface: bg, onSurface: fg),
    scaffoldBackgroundColor: bg,
    appBarTheme: AppBarTheme(backgroundColor: bg, foregroundColor: fg),""",
"""    ).copyWith(
      primary: teal,
      onPrimary: Colors.white,
      secondary: gold,
      onSecondary: teal,
      tertiary: gold,
      surface: bg,
      onSurface: fg,
    ),
    scaffoldBackgroundColor: bg,
    appBarTheme: AppBarTheme(backgroundColor: bg, foregroundColor: fg),
    cardTheme: CardThemeData(
      color: dark ? const Color(0xFF1C5969) : const Color(0xFFFBF5E6),
      surfaceTintColor: gold.withOpacity(0.08),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(14),
        side: BorderSide(color: gold.withOpacity(dark ? 0.8 : 0.65)),
      ),
    ),""",
"global petrol/gold theme")
_follow = _follow.replace("      return Colors.white;\n  }\n}\n\nclass App", "      return const Color(0xFFFBF5E6);\n  }\n}\n\nclass App", 1)

# بطاقة اختبر نفسك: تبقى أسئلة الأحكام والحفظ فقط.
_replace_once(
"""              ListTile(
                leading: const Icon(Icons.extension_rounded),
                title: const Text('تحدي اكتشاف الآية'),
                onTap: () {
                  Navigator.pop(sheetContext);
                  push(context, const AyahChallengePage());
                },
              ),
""",
"",
"remove ayah challenge option")

# إزالة بدء ختمة جديدة من صفحة لكي لا يهجر فقط؛ يبقى زر الإضافة في الختمات والإنجاز.
_replace_once(
"""              if (d.isNotEmpty)
                Align(
                  alignment: AlignmentDirectional.centerStart,
                  child: TextButton(
                      onPressed: () => confirmReset(context),
                      child: const Text('بدء ختمة جديدة')),
                ),
""",
"",
"remove khatma reset button from لكي لا يهجر")
_kstart = _follow.index("  Future<void> confirmReset(BuildContext context) async {", _follow.index("class KhatmaPage"))
_kend = _follow.index("\n  @override\n  Widget build(BuildContext context)", _kstart)
_follow = _follow[:_kstart] + _follow[_kend:]

# مشغل الموقع الرسمي يفتح داخل التطبيق بدلاً من إخراج المستخدم إلى المتصفح.
if "package:webview_flutter/webview_flutter.dart" not in _follow:
    _replace_once(
        "import 'package:url_launcher/url_launcher.dart';\n",
        "import 'package:webview_flutter/webview_flutter.dart';\n",
        "replace url launcher import with webview",
    )
else:
    _follow = _follow.replace("import 'package:url_launcher/url_launcher.dart';\n", "")
_replace_once(
"""      onTap: () async {
        final opened = await launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication);
        if (!opened && context.mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('تعذّر فتح الموقع الرسمي حالياً.')),
          );
        }
      },""",
"""      onTap: () {
        Navigator.of(context).push(MaterialPageRoute<void>(
          builder: (_) => OfficialRadioWebPage(title: name, url: url),
        ));
      },""",
"official radio in-app navigation")
_follow = _follow.replace("url: 'https://www.dar-alquran.org/'),", "url: 'https://www.dar-alquran.org/sound'),", 1)
_follow = _follow.replace("url: 'https://www.youtube.com/@إذاعةالفرقان-ن7م'),", "url: 'https://www.youtube.com/@إذاعةالفرقان-ن7م/live'),", 1)

# الصف الأول يعرض كل محاور ملف التجويد المعتمد داخل المشروع مع أمثلة قرآنية متعددة.
_beg_start = _follow.index("  Widget beginner(BuildContext context) => Column(children: [", _follow.index("class FirdawsClassPage"))
_beg_end = _follow.index("\n\n  static const makharij", _beg_start)
_beginner = r"""  Widget beginner(BuildContext context) => Column(children: [
    for (final section in tajweed)
      lesson(context, section.$1, section.$2.join('\n'),
        _tajweedExamples[section.$1] ?? 'تُطبّق القاعدة على مواضعها في التلاوة مع التلقي والمشافهة.'),
  ]);

  static const Map<String, String> _tajweedExamples = {
    'الاستعاذة والبسملة': 'أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ • بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ',
    'النون الساكنة والتنوين': 'مِنْ هَادٍ • مَنْ يَعْمَلْ • مِنْ رَبِّهِمْ • مِنْ بَعْدِ • مِنْ قَبْلُ • عَلِيمٌ حَكِيمٌ • غَفُورٌ رَحِيمٌ',
    'الميم الساكنة': 'تَرْمِيهِمْ بِحِجَارَةٍ • لَهُمْ مَا يَشَاءُونَ • أَنْعَمْتَ عَلَيْهِمْ • هُمْ فِيهَا',
    'الغنة والقلقلة': 'إِنَّ • ثُمَّ • يَجْعَلُونَ • أَحَدْ عند الوقف • الْفَلَقْ عند الوقف',
    'اللامات': 'الْقَمَرُ • الشَّمْسُ • قُلِ اللَّهُمَّ • بِاللَّهِ',
    'التفخيم والترقيق': 'قَالَ • خَلَقَ • سَبِيلِ اللَّهِ • بِسْمِ اللَّهِ',
    'أحكام الراء': 'رَبِّ • رِزْقًا • قُرْآنًا • مِرْيَةٍ',
    'المدود': 'قَالَ • يَقُولُ • قِيلَ • جَاءَ • بِمَا أُنْزِلَ • الضَّالِّينَ',
    'مواضع أداء خاصة لحفص': 'عِوَجًا • مَرْقَدِنَا • مَنْ رَاقٍ • بَلْ رَانَ • مَجْرَاهَا • تَأْمَنَّا',
  };"""
_follow = _follow[:_beg_start] + _beginner + _follow[_beg_end:]

# أمثلة متعددة لكل حكم من أحكام النون والميم الساكنتين.
_noon_start = _follow.index("  Widget noonRules(BuildContext context) => Column(children: [", _follow.index("class FirdawsClassPage"))
_noon_end = _follow.index("\n\n  Widget maddRules", _noon_start)
_noon = r"""  Widget noonRules(BuildContext context) => Column(children: [
    lesson(context, '١. الإظهار الحلقي',
      'حروفه: ء، هـ، ع، ح، غ، خ. تُظهر النون الساكنة أو التنوين بوضوح من غير إدغام.',
      'مَنْ آمَنَ • مِنْ هَادٍ • أَنْعَمْتَ • مِنْ عِلْمٍ • عَلِيمٌ حَكِيمٌ • سَمِيعٌ عَلِيمٌ • مِنْ غِلٍّ • مِنْ خَيْرٍ'),
    lesson(context, '٢. الإدغام بغنة',
      'حروفه: ي، ن، م، و، وتُدغم النون أو التنوين مع غنة مقدارها حركتان، ويكون في كلمتين.',
      'مَنْ يَعْمَلْ • مِنْ نِعْمَةٍ • مِنْ مَاءٍ • مِنْ وَالٍ • وُجُوهٌ يَوْمَئِذٍ • قَوْمًا يَعْلَمُونَ'),
    lesson(context, '٣. الإدغام بغير غنة',
      'حرفاه: ل، ر. تُدغم النون أو التنوين فيهما من غير غنة.',
      'مِنْ لَدُنْهُ • مِنْ رَبِّهِمْ • هُدًى لِلْمُتَّقِينَ • غَفُورٌ رَحِيمٌ • سَمِيعٌ لِمَنْ'),
    lesson(context, '٤. الإقلاب',
      'حرفه الباء فقط؛ تُقلب النون الساكنة أو التنوين ميماً مخفاة مع الغنة.',
      'مِنْ بَعْدِ • أَنْبِئْهُمْ • سَمِيعٌ بَصِيرٌ • عَلِيمٌ بِذَاتِ الصُّدُورِ • لَنَسْفَعًا بِالنَّاصِيَةِ'),
    lesson(context, '٥. الإخفاء الحقيقي',
      'حروفه خمسة عشر حرفاً: ص ذ ث ك ج ش ق س د ط ز ف ت ض ظ. يكون النطق بين الإظهار والإدغام مع غنة.',
      'مِنْ قَبْلُ • أَنْفُسَكُمْ • مِنْ شَرِّ • مِنْ ذَكَرٍ • قَوْمًا طَاغِينَ • رِيحًا صَرْصَرًا • ظِلًّا ظَلِيلًا • أَنْتُمْ'),
    lesson(context, '٦. الإظهار المطلق',
      'تُظهر النون الساكنة إذا اجتمعت مع الواو أو الياء في كلمة واحدة في الكلمات الأربع المشهورة.',
      'الدُّنْيَا • بُنْيَانٌ • صِنْوَانٌ • قِنْوَانٌ'),
    lesson(context, '٧. أحكام الميم الساكنة',
      'الإخفاء الشفوي مع الباء، والإدغام الشفوي مع الميم، والإظهار الشفوي مع بقية الحروف.',
      'تَرْمِيهِمْ بِحِجَارَةٍ • لَهُمْ مَا يَشَاءُونَ • أَنْعَمْتَ عَلَيْهِمْ • هُمْ فِيهَا'),
  ]);"""
_follow = _follow[:_noon_start] + _noon + _follow[_noon_end:]

# أمثلة كثيرة للمدود الرئيسة والملحقة.
_madd_start = _follow.index("  Widget maddRules(BuildContext context) => Column(children: [", _follow.index("class FirdawsClassPage"))
_madd_end = _follow.index("\n\n  @override\n  Widget build", _madd_start)
_madd = r"""  Widget maddRules(BuildContext context) => Column(children: [
    lesson(context, '١. المد الطبيعي (الأصلي)',
      'لا تقوم ذات حرف المد إلا به، ولا يتوقف على همز أو سكون، ومقداره حركتان.',
      'قَالَ • كَانَ • يَقُولُ • نُوحِيهَا • قِيلَ • فِي'),
    lesson(context, '٢. المد الواجب المتصل',
      'أن يأتي الهمز بعد حرف المد في الكلمة نفسها، ومقداره أربع أو خمس حركات من طريق الشاطبية.',
      'جَاءَ • السَّمَاءِ • سُوءَ • هَنِيئًا • الْمَلَائِكَةُ'),
    lesson(context, '٣. المد الجائز المنفصل',
      'أن يأتي حرف المد في آخر كلمة والهمز في أول الكلمة التالية، ومقداره أربع أو خمس حركات من طريق الشاطبية.',
      'بِمَا أُنْزِلَ • يَا أَيُّهَا • إِنَّا أَعْطَيْنَاكَ • قُوا أَنْفُسَكُمْ'),
    lesson(context, '٤. مد البدل',
      'أن تتقدم الهمزة على حرف المد في كلمة واحدة، ومقداره حركتان في رواية حفص من طريق الشاطبية.',
      'آمَنُوا • إِيمَانًا • أُوتُوا • آدَمَ • إِيتَاءِ'),
    lesson(context, '٥. المد العارض للسكون',
      'أن يأتي بعد حرف المد حرف متحرك يسكن لأجل الوقف. يجوز مده حركتين أو أربعاً أو ستاً.',
      'الْعَالَمِينَ • الرَّحِيمِ • نَسْتَعِينُ • يُؤْمِنُونَ عند الوقف'),
    lesson(context, '٦. المد اللازم الكلمي',
      'أن يأتي بعد حرف المد سكون أصلي في الكلمة، ومقداره ست حركات.',
      'الضَّالِّينَ • الْحَاقَّةُ • الصَّاخَّةُ'),
    lesson(context, '٧. المد اللازم الحرفي',
      'يكون في الحروف المقطعة في أوائل السور، ومقداره ست حركات في حروفه اللازمة.',
      'الم • كهيعص • طسم • ن'),
    lesson(context, '٨. مد اللين',
      'واو أو ياء ساكنتان مفتوح ما قبلهما، وبعدهما سكون عارض للوقف. يجوز مده حركتين أو أربعاً أو ستاً.',
      'خَوْفٍ • الْبَيْتِ • قُرَيْشٍ عند الوقف'),
    lesson(context, '٩. صلة هاء الضمير',
      'الصغرى حركتان إذا لم يأت بعدها همز، والكبرى أربع أو خمس حركات إذا جاء بعدها همز.',
      'إِنَّهُ كَانَ • مَالَهُ أَخْلَدَهُ • بِهِ أَحَدًا'),
    lesson(context, '١٠. مد العوض',
      'يكون عند الوقف على تنوين الفتح، ويُعوض عنه ألف بمقدار حركتين، ما عدا التاء المربوطة.',
      'عَلِيمًا عند الوقف • حَكِيمًا عند الوقف • غَفُورًا عند الوقف'),
    lesson(context, '١١. مد التمكين',
      'يكون عند اجتماع ياءين، الأولى مشددة مكسورة والثانية مدية، لبيان الياء من غير إدغام.',
      'النَّبِيِّينَ • حُيِّيْتُمْ'),
  ]);"""
_follow = _follow[:_madd_start] + _madd + _follow[_madd_end:]

# مثال قرآني لكل حرف داخل بطاقة مخرجه وصفاته.
_letter_anchor = "  static const hams = {"
_letter_examples = r"""  static const Map<String, String> letterExamples = {
    'ء':'أَنْعَمْتَ • سَأَلَ', 'ا':'قَالَ • كَانَ', 'ب':'بِسْمِ • رَبِّ', 'ت':'تَابَ • أَنْتُمْ',
    'ث':'ثَوَابًا • الْكَوْثَرَ', 'ج':'جَنَّةٍ • جَعَلَ', 'ح':'الْحَمْدُ • حَكِيمٌ', 'خ':'خَلَقَ • خَيْرٌ',
    'د':'دِينِ • قَدْ', 'ذ':'ذَٰلِكَ • إِذَا', 'ر':'رَبِّ • الرَّحْمَٰنِ', 'ز':'زُلْزِلَتْ • زَكَرِيَّا',
    'س':'السَّمَاءِ • سَمِيعٌ', 'ش':'شَمْسٍ • شَاءَ', 'ص':'صِرَاطَ • صَبَرُوا', 'ض':'الضَّالِّينَ • أَرْضِ',
    'ط':'طَيِّبًا • طَغَىٰ', 'ظ':'ظَلَمُوا • عَظِيمٌ', 'ع':'عَلِيمٌ • عَبْدًا', 'غ':'غَفُورٌ • غَيْرِ',
    'ف':'فَلَقِ • فَتْحًا', 'ق':'قُلْ • الْقُرْآنُ', 'ك':'كِتَابٌ • كَانَ', 'ل':'اللَّهُ • لَيْلَةِ',
    'م':'مَالِكِ • مُؤْمِنُونَ', 'ن':'نَعْبُدُ • النَّاسِ', 'ه':'هُدًى • هَٰذَا', 'و':'وَالضُّحَىٰ • يَقُولُ',
    'ي':'يَوْمِ • قِيلَ',
  };
"""
_replace_once(_letter_anchor, _letter_examples + _letter_anchor, "letter examples map")
_replace_once(
"""              const SizedBox(height: 5),
              const Align(alignment: Alignment.centerRight,
                child: Text('تدرّب على الحرف ضمن تلاوة واضحة مع مراعاة مخرجه وصفاته.')),
              const SizedBox(height: 5),
              const Align(alignment: Alignment.centerRight,
                child: Text('التسجيل الصوتي الفردي المعتمد لهذا الحرف سيضاف عند توفير عينة موثوقة.',
                  style: TextStyle(fontSize: 11, color: Colors.blueGrey))),""",
"""              const SizedBox(height: 5),
              Align(alignment: Alignment.centerRight,
                child: Text('أمثلة قرآنية: ' + (letterExamples[letter] ?? ''))),
              const SizedBox(height: 5),
              const Align(alignment: Alignment.centerRight,
                child: Text('اقرأ المثال بصوت واضح، وراعِ المخرج والصفة، ثم اعرض نطقك على معلّم متقن. التسجيل الصوتي المعتمد يضاف عند توفير مصدر موثوق.',
                  style: TextStyle(fontSize: 11, color: Colors.blueGrey, height: 1.5))),""",
"letter examples display")

# صفحة مشغل داخل التطبيق للمصادر الرسمية؛ صفحات الويب تتضمن مشغلاتها الخاصة.
if "class OfficialRadioWebPage extends StatefulWidget" not in _follow:
    _follow += r'''

class OfficialRadioWebPage extends StatefulWidget {
  const OfficialRadioWebPage({super.key, required this.title, required this.url});
  final String title;
  final String url;
  @override
  State<OfficialRadioWebPage> createState() => _OfficialRadioWebPageState();
}

class _OfficialRadioWebPageState extends State<OfficialRadioWebPage> {
  late final WebViewController _controller;
  int _progress = 0;
  @override
  void initState() {
    super.initState();
    _controller = WebViewController()
      ..setJavaScriptMode(JavaScriptMode.unrestricted)
      ..setNavigationDelegate(NavigationDelegate(
        onProgress: (value) { if (mounted) setState(() => _progress = value); },
      ))
      ..loadRequest(Uri.parse(widget.url));
  }
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: Text(widget.title)),
    body: Column(children: [
      if (_progress < 100) LinearProgressIndicator(value: _progress / 100, color: gold, backgroundColor: teal.withOpacity(0.15)),
      Expanded(child: WebViewWidget(controller: _controller)),
    ]),
  );
}
'''
_follow_path.write_text(_follow, encoding="utf-8")

# اعتماد webview_flutter بدلاً من فتح مواقع الإذاعات خارج التطبيق.
_pubspec_path = Path("pubspec.yaml")
_pubspec = _pubspec_path.read_text(encoding="utf-8")
if "  webview_flutter:" not in _pubspec:
    if "  url_launcher: ^6.3.2\n" in _pubspec:
        _pubspec = _pubspec.replace("  url_launcher: ^6.3.2\n", "  webview_flutter: ^4.10.0\n", 1)
    else:
        _anchor = "  wakelock_plus: ^1.2.8\n"
        if _pubspec.count(_anchor) != 1:
            raise SystemExit("Could not add webview_flutter dependency")
        _pubspec = _pubspec.replace(_anchor, _anchor + "  webview_flutter: ^4.10.0\n", 1)
_pubspec = _pubspec.replace("  url_launcher: ^6.3.2\n", "")
_pubspec_path.write_text(_pubspec, encoding="utf-8")
print("Applied final brand, khatma, quiz, expanded tajweed school and in-app radio web players.")

