import 'dart:async';

import 'package:flutter/material.dart';
import 'package:mushaf_text/mushaf_text.dart' as mushaf;
import 'package:permission_handler/permission_handler.dart';
import 'package:recite_quran/recite_quran.dart' as offline;

List<String> splitRecitationWords(String text) => text
    .replaceAll(RegExp(r'[۞۩۝]'), '')
    .trim()
    .split(RegExp(r'\s+'))
    .where((word) => word.isNotEmpty)
    .toList(growable: false);

String _arabicDigits(int value) => value.toString().replaceAllMapped(
      RegExp(r'[0-9]'),
      (match) => '٠١٢٣٤٥٦٧٨٩'[int.parse(match[0]!)],
    );

String _normaliseArabicWord(String value) => value
    .replaceAll('ـ', '')
    .replaceAll(RegExp(r'[\u064B-\u065F\u0670\u06D6-\u06ED]'), '')
    .replaceAll(RegExp(r'[۞۩۝]'), '')
    .replaceAll(RegExp(r'[أإآٱ]'), 'ا')
    .replaceAll('ى', 'ي')
    .replaceAll('ؤ', 'و')
    .replaceAll('ئ', 'ي')
    .trim();

enum _WordStatus { correct, error }

class _TrackedVerse {
  final mushaf.Ayah ayah;
  final List<String> words;
  final GlobalKey key = GlobalKey();

  _TrackedVerse(this.ayah, this.words);
}

class RecitationTrackingPage extends StatefulWidget {
  const RecitationTrackingPage({super.key, required this.page});

  final int page;

  @override
  State<RecitationTrackingPage> createState() => _RecitationTrackingPageState();
}

class _RecitationTrackingPageState extends State<RecitationTrackingPage> {
  final offline.AudioProcessor _audio = offline.AudioProcessor();
  final ScrollController _scrollController = ScrollController();
  final Map<String, _WordStatus> _statuses = {};
  final Map<String, String> _notes = {};

  offline.QuranRepository? _repository;
  offline.ReciteQuran? _tracker;
  StreamSubscription<offline.WordMatchedEvent>? _wordSubscription;

  List<_TrackedVerse> _verses = const [];
  List<int> _pageSurahs = const [];
  final Map<int, Map<int, List<String>>> _keysBySurahAndGlobalWord = {};
  final Map<int, int> _firstGlobalWordBySurah = {};
  final Map<int, int> _lastGlobalWordBySurah = {};

  String? _pageError;
  String? _engineError;
  String? _activeWord;
  String? _lastFeedback;
  bool _pageLoading = true;
  bool _engineLoading = false;
  bool _engineReady = false;
  bool _recording = false;
  int _segmentIndex = 0;

  int get _correctCount =>
      _statuses.values.where((status) => status == _WordStatus.correct).length;
  int get _errorCount =>
      _statuses.values.where((status) => status == _WordStatus.error).length;

  @override
  void initState() {
    super.initState();
    unawaited(_preparePage());
  }

  Future<void> _preparePage() async {
    try {
      final ayahs = await mushaf.Quran.page(widget.page);
      if (ayahs.isEmpty) throw StateError('لا توجد آيات مسجلة لهذه الصفحة.');
      final verses = <_TrackedVerse>[];
      for (final ayah in ayahs) {
        final words = splitRecitationWords(ayah.text);
        if (words.isEmpty) {
          throw StateError('تعذّر قراءة كلمات الآية ${ayah.surah}:${ayah.number}.');
        }
        verses.add(_TrackedVerse(ayah, words));
      }
      if (!mounted) return;
      setState(() {
        _verses = verses;
        _pageSurahs = verses.map((verse) => verse.ayah.surah).toSet().toList();
        _pageLoading = false;
      });
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _pageLoading = false;
        _pageError = error.toString().replaceFirst('Bad state: ', '');
      });
    }
  }

  Future<void> _initializeEngine() async {
    if (_engineLoading || _engineReady || _verses.isEmpty) return;
    setState(() {
      _engineLoading = true;
      _engineError = null;
      _lastFeedback = 'تهيئة النموذج المحلي المضمّن في التطبيق…';
    });

    offline.ReciteQuran? tracker;
    try {
      final repository = offline.QuranRepository(offline.QuranMetadataService());
      for (final surah in _pageSurahs) {
        await repository.loadSurahAsync(surah);
      }

      final keysBySurah = <int, Map<int, List<String>>>{};
      final firstBySurah = <int, int>{};
      final lastBySurah = <int, int>{};

      for (final verse in _verses) {
        final ayah = verse.ayah;
        final sourceVerse = repository.getVerse(ayah.surah, ayah.number);
        if (sourceVerse == null ||
            sourceVerse.uthmaniWords.length != verse.words.length ||
            sourceVerse.wordMap.length != verse.words.length) {
          throw StateError(
            'تعذّرت مطابقة عدد كلمات الآية ${ayah.surah}:${ayah.number} '
            'مع المرجع الصوتي؛ أوقفت التلوين لمنع تحديد موضع خاطئ.',
          );
        }

        final sourceWords = repository.getSurahWords(ayah.surah);
        for (var displayIndex = 0; displayIndex < verse.words.length; displayIndex++) {
          if (_normaliseArabicWord(sourceVerse.uthmaniWords[displayIndex]) !=
              _normaliseArabicWord(verse.words[displayIndex])) {
            throw StateError(
              'اختلف نص الكلمة رقم ${displayIndex + 1} في الآية '
              '${ayah.surah}:${ayah.number} بين المصحف والمرجع الصوتي؛ '
              'أوقفت التلوين حفاظاً على دقة الموضع.',
            );
          }

          final phonemeIndex = sourceVerse.wordMap[displayIndex];
          final matchedSourceWords = sourceWords.where((word) =>
              word.ayah == ayah.number && word.wordInAyah == phonemeIndex);
          if (matchedSourceWords.length != 1) {
            throw StateError(
              'تعذّر بناء ربط آمن لكلمات الآية ${ayah.surah}:${ayah.number}.',
            );
          }

          final globalWordIndex = matchedSourceWords.single.globalIndex;
          final key = '${ayah.surah}:${ayah.number}:${displayIndex + 1}';
          keysBySurah
              .putIfAbsent(ayah.surah, () => {})
              .putIfAbsent(globalWordIndex, () => <String>[])
              .add(key);

          firstBySurah.update(
            ayah.surah,
            (current) => current < globalWordIndex ? current : globalWordIndex,
            ifAbsent: () => globalWordIndex,
          );
          lastBySurah.update(
            ayah.surah,
            (current) => current > globalWordIndex ? current : globalWordIndex,
            ifAbsent: () => globalWordIndex,
          );
        }
      }

      tracker = offline.ReciteQuran(
        repository: repository,
        config: offline.TrackerConfig.normal(enableAutoReanchor: true),
        isTajweed: true,
      );
      await tracker.initialize();
      if (!mounted) {
        tracker.dispose();
        return;
      }

      _repository = repository;
      _tracker = tracker;
      _keysBySurahAndGlobalWord
        ..clear()
        ..addAll(keysBySurah);
      _firstGlobalWordBySurah
        ..clear()
        ..addAll(firstBySurah);
      _lastGlobalWordBySurah
        ..clear()
        ..addAll(lastBySurah);
      _segmentIndex = 0;
      _setActiveSurahTarget();
      _wordSubscription = tracker.onWordMatched.listen(_handleWordMatched);

      setState(() {
        _engineReady = true;
        _engineLoading = false;
        _lastFeedback = 'المحرك جاهز — التعرّف والتقييم يعملان على الجهاز دون إنترنت.';
      });
    } catch (error) {
      tracker?.dispose();
      if (!mounted) return;
      setState(() {
        _engineLoading = false;
        _engineError = error.toString().replaceFirst('Bad state: ', '');
        _lastFeedback = null;
      });
    }
  }

  void _setActiveSurahTarget() {
    final tracker = _tracker;
    if (tracker == null || _segmentIndex >= _pageSurahs.length) return;
    final surah = _pageSurahs[_segmentIndex];
    final startWord = _firstGlobalWordBySurah[surah];
    if (startWord == null) return;
    tracker.setTargetSurah(surah, startGlobalWord: startWord, forceClear: true);
  }

  Future<void> _toggleRecording() async {
    if (!_engineReady) {
      await _initializeEngine();
      return;
    }
    if (_recording) {
      await _stopRecording();
    } else {
      await _startRecording();
    }
  }

  Future<void> _startRecording() async {
    final tracker = _tracker;
    if (tracker == null) return;
    try {
      final permission = await Permission.microphone.request();
      if (!permission.isGranted) {
        if (mounted) {
          setState(() => _engineError =
              'يحتاج التتبع إلى إذن الميكروفون من إعدادات الجهاز.');
        }
        return;
      }

      _statuses.clear();
      _notes.clear();
      _activeWord = null;
      _lastFeedback = null;
      _segmentIndex = 0;
      _setActiveSurahTarget();
      tracker.resetBuffer();

      await _audio.start(
        onChunk: (chunk, isFinal) {
          tracker.feedAudioChunk(chunk, isFinal: isFinal);
        },
      );
      if (mounted) {
        setState(() {
          _recording = true;
          _engineError = null;
        });
      }
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _recording = false;
        _engineError = 'تعذّر تشغيل الميكروفون أو النموذج المحلي: $error';
      });
    }
  }

  Future<void> _stopRecording() async {
    try {
      await _audio.stop();
      _tracker?.resetBuffer();
    } catch (error) {
      if (mounted) {
        setState(() => _engineError = 'تعذّر إيقاف التسجيل بصورة سليمة: $error');
      }
    }
    if (mounted) setState(() => _recording = false);
  }

  void _handleWordMatched(offline.WordMatchedEvent event) {
    if (!mounted || !_recording || _segmentIndex >= _pageSurahs.length) return;
    final surah = _pageSurahs[_segmentIndex];
    final pageKeys = _keysBySurahAndGlobalWord[surah];
    final matchedKeys = pageKeys?[event.wordId];
    if (matchedKeys == null || matchedKeys.isEmpty || event.isNeutral) return;

    final hasTajweedIssue = event.tajweedErrors?.isNotEmpty ?? false;
    final isError = event.isRed || hasTajweedIssue;
    final status = isError ? _WordStatus.error : _WordStatus.correct;
    final note = isError
        ? (hasTajweedIssue
            ? 'رصد المحرك ملاحظة في مطابقة اللفظ أو بعض أحكام المدّ والغنّة والشدة. أعد الكلمة واعرضها على معلّم متقن.'
            : 'لم تتطابق القراءة مع الكلمة المرجعية بدرجة كافية. أعد قراءتها بهدوء.')
        : null;

    setState(() {
      for (final key in matchedKeys) {
        _statuses[key] = status;
        if (note != null) {
          _notes[key] = note;
        } else {
          _notes.remove(key);
        }
      }
      _activeWord = matchedKeys.last;
      _lastFeedback = note ?? 'تمت مطابقة الكلمة مع المرجع الصوتي.';
    });

    final match = RegExp(r'^(\d+):(\d+):').firstMatch(matchedKeys.first);
    if (match != null) {
      _scrollToAyah(int.parse(match.group(1)!), int.parse(match.group(2)!));
    }

    final lastGlobalIndex = _lastGlobalWordBySurah[surah];
    if (lastGlobalIndex != null &&
        event.wordId >= lastGlobalIndex &&
        _segmentIndex + 1 < _pageSurahs.length) {
      _segmentIndex++;
      _setActiveSurahTarget();
    }
  }

  void _scrollToAyah(int surah, int ayah) {
    final tracked = _verses.where(
      (verse) => verse.ayah.surah == surah && verse.ayah.number == ayah,
    );
    if (tracked.isEmpty) return;
    final targetContext = tracked.first.key.currentContext;
    if (targetContext == null) return;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted || !targetContext.mounted) return;
      Scrollable.ensureVisible(
        targetContext,
        duration: const Duration(milliseconds: 220),
        alignment: 0.35,
        curve: Curves.easeOut,
      );
    });
  }

  Color _wordColor(String key, ColorScheme colors) {
    if (key == _activeWord && !_statuses.containsKey(key)) return colors.primary;
    return switch (_statuses[key]) {
      _WordStatus.correct => const Color(0xFF17834B),
      _WordStatus.error => const Color(0xFFD32F2F),
      null => colors.onSurface,
    };
  }

  void _showWordNote(String key) {
    final note = _notes[key];
    if (note == null || note.isEmpty) return;
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      builder: (context) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Text(
            note,
            textAlign: TextAlign.center,
            style: const TextStyle(fontSize: 17, height: 1.7),
          ),
        ),
      ),
    );
  }

  @override
  void dispose() {
    _scrollController.dispose();
    unawaited(_wordSubscription?.cancel());
    unawaited(_audio.stop());
    _tracker?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Scaffold(
      appBar: AppBar(
        title: Text('متابعة التلاوة • صفحة ${_arabicDigits(widget.page)}'),
        centerTitle: true,
      ),
      body: SafeArea(
        child: Column(
          children: [
            _buildStatusCard(colors),
            if (_engineError != null)
              Padding(
                padding: const EdgeInsetsDirectional.fromSTEB(12, 0, 12, 8),
                child: Text(
                  _engineError!,
                  style: const TextStyle(color: Color(0xFFD32F2F)),
                  textAlign: TextAlign.center,
                ),
              ),
            Expanded(child: _buildVerses(colors)),
            _buildControls(),
          ],
        ),
      ),
    );
  }

  Widget _buildStatusCard(ColorScheme colors) {
    return Card(
      margin: const EdgeInsets.fromLTRB(12, 10, 12, 8),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          children: [
            Wrap(
              spacing: 14,
              runSpacing: 6,
              alignment: WrapAlignment.center,
              children: [
                _legend('مطابقة', const Color(0xFF17834B)),
                _legend('خطأ لفظي / تنبيه تجويد', const Color(0xFFD32F2F)),
              ],
            ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 16,
              alignment: WrapAlignment.center,
              children: [
                Text(
                  'مطابقة ${_arabicDigits(_correctCount)}',
                  style: const TextStyle(
                    color: Color(0xFF17834B),
                    fontWeight: FontWeight.w700,
                  ),
                ),
                Text(
                  'أخطاء ${_arabicDigits(_errorCount)}',
                  style: const TextStyle(
                    color: Color(0xFFD32F2F),
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ],
            ),
            if (_lastFeedback != null) ...[
              const SizedBox(height: 6),
              Text(
                _lastFeedback!,
                textAlign: TextAlign.center,
                style: TextStyle(color: colors.onSurfaceVariant, fontSize: 12),
              ),
            ],
            const SizedBox(height: 4),
            const Text(
              'النموذج الصوتي مضمّن ويعمل دون اتصال. يرصد مطابقة اللفظ وبعض أحكام المدّ والغنّة والشدة، ولا يشخّص جميع الحركات والقلقلة تشخيصاً كاملاً. التقييم مساعد تدريبي وقد يخطئ، ولا يغني عن معلّم متقن.',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 11, height: 1.5),
            ),
          ],
        ),
      ),
    );
  }

  Widget _legend(String label, Color color) => Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 9,
            height: 9,
            decoration: BoxDecoration(color: color, shape: BoxShape.circle),
          ),
          const SizedBox(width: 4),
          Text(label, style: const TextStyle(fontSize: 11)),
        ],
      );

  Widget _buildVerses(ColorScheme colors) {
    if (_pageLoading) return const Center(child: CircularProgressIndicator());
    if (_pageError != null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Text(
            _pageError!,
            textAlign: TextAlign.center,
            style: const TextStyle(color: Color(0xFFD32F2F), height: 1.7),
          ),
        ),
      );
    }
    return ListView.builder(
      controller: _scrollController,
      padding: const EdgeInsets.fromLTRB(12, 4, 12, 12),
      itemCount: _verses.length,
      itemBuilder: (context, index) {
        final verse = _verses[index];
        final ayah = verse.ayah;
        return Card(
          key: verse.key,
          margin: const EdgeInsets.only(bottom: 8),
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Align(
                  alignment: AlignmentDirectional.centerStart,
                  child: Text(
                    '${ayah.surah}:${_arabicDigits(ayah.number)}',
                    style: TextStyle(
                      fontSize: 10,
                      color: colors.onSurfaceVariant,
                    ),
                  ),
                ),
                const SizedBox(height: 5),
                Wrap(
                  textDirection: TextDirection.rtl,
                  spacing: 7,
                  runSpacing: 9,
                  children: [
                    for (var wordIndex = 0; wordIndex < verse.words.length; wordIndex++)
                      _buildWord(
                        ayah,
                        wordIndex,
                        verse.words[wordIndex],
                        colors,
                      ),
                  ],
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildWord(
    mushaf.Ayah ayah,
    int index,
    String text,
    ColorScheme colors,
  ) {
    final key = '${ayah.surah}:${ayah.number}:${index + 1}';
    final active = key == _activeWord;
    return InkWell(
      borderRadius: BorderRadius.circular(6),
      onTap: () => _showWordNote(key),
      child: DecoratedBox(
        decoration: BoxDecoration(
          color: active ? colors.primary.withValues(alpha: 0.10) : Colors.transparent,
          borderRadius: BorderRadius.circular(6),
        ),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 2, vertical: 1),
          child: Text(
            text,
            textDirection: TextDirection.rtl,
            style: TextStyle(
              fontFamily: 'KFGQPCUthmanicHafsV22',
              fontSize: 23,
              height: 1.65,
              color: _wordColor(key, colors),
              fontWeight: _statuses.containsKey(key)
                  ? FontWeight.w700
                  : FontWeight.normal,
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildControls() {
    return SafeArea(
      top: false,
      child: Padding(
        padding: const EdgeInsets.fromLTRB(12, 4, 12, 10),
        child: SizedBox(
          width: double.infinity,
          child: FilledButton.icon(
            onPressed: _pageError != null || _pageLoading || _engineLoading
                ? null
                : _toggleRecording,
            icon: Icon(
              _recording
                  ? Icons.stop_circle_outlined
                  : _engineReady
                      ? Icons.mic_rounded
                      : Icons.settings_voice_rounded,
            ),
            label: Text(
              _recording
                  ? 'إيقاف التلاوة'
                  : _engineReady
                      ? 'ابدأ القراءة والتصحيح الصوتي'
                      : 'تهيئة محرك التصحيح دون إنترنت',
            ),
            style: FilledButton.styleFrom(
              backgroundColor: _recording
                  ? const Color(0xFFB3261E)
                  : const Color(0xFF123E50),
              foregroundColor: Colors.white,
              padding: const EdgeInsets.symmetric(vertical: 14),
            ),
          ),
        ),
      ),
    );
  }
}
