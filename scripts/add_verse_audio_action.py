#!/usr/bin/env python3
"""Add exact-ayah playback to the Mushaf long-press menu."""
from pathlib import Path

path = Path("lib/main.dart")
source = path.read_text(encoding="utf-8")


def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count}")
    source = source.replace(old, new, 1)


if "Future<void> _playSingleAyah(" in source:
    raise SystemExit("Single-ayah playback is already installed; refusing duplicate patch.")

replace_once(
    "Timer? quranRadioSleepTimer;\n",
    "Timer? quranRadioSleepTimer;\n"
    "StreamSubscription<Duration>? quranAyahStopSubscription;\n",
    "register single-ayah stop subscription",
)

menu_anchor = """                          ListTile(
                            leading: const Icon(Icons.menu_book_outlined),
                            title: const Text('التفسير'),
                            onTap: () {
                              Navigator.pop(sheetContext);
                              push(context, TafsirReaderPage(surah: s, ayah: v));
                            },
                          ),
"""
menu_replacement = """                          ListTile(
                            leading: const Icon(Icons.headphones_rounded),
                            title: const Text('استماع الآية'),
                            subtitle: const Text('محمود خليل الحصري • حفص عن عاصم'),
                            onTap: () {
                              Navigator.pop(sheetContext);
                              unawaited(_playSingleAyah(s, v));
                            },
                          ),
""" + menu_anchor
replace_once(menu_anchor, menu_replacement, "add single-ayah action")

method_anchor = "  void finishPageAndNext() {\n"
method = r'''
  Future<void> _playSingleAyah(int surah, int ayah) async {
    final dio = Dio(
      BaseOptions(
        connectTimeout: const Duration(seconds: 15),
        receiveTimeout: const Duration(seconds: 20),
        sendTimeout: const Duration(seconds: 15),
        responseType: ResponseType.json,
      ),
    );
    final mediaId = 'ayah-' + surah.toString() + '-' + ayah.toString();
    try {
      final baseUrl =
          'https://api.mp3quran.net/v4/recitations/mahmoud-husary/r1/surahs/' +
              surah.toString();

      // Resolve the official audio URL from the API instead of guessing a CDN path.
      final audioResponse = await dio.get<Object>(baseUrl);
      final audioEnvelope = audioResponse.data;
      if (audioEnvelope is! Map || audioEnvelope['data'] is! Map) {
        throw const FormatException('استجابة مصدر الصوت غير مكتملة.');
      }
      final audioData = audioEnvelope['data'] as Map;
      final files = audioData['files'];
      if (files is! Map || files['original'] is! Map) {
        throw const FormatException('ملف التلاوة الأصلي غير متاح لهذه السورة.');
      }
      final original = files['original'] as Map;
      final audioUrl = original['url'];
      if (audioUrl is! String ||
          !(audioUrl.startsWith('https://') || audioUrl.startsWith('http://'))) {
        throw const FormatException('رابط التلاوة غير صالح.');
      }

      // The API returns [ayah, start_ms, end_ms]; all=true avoids partial pages.
      final timingsResponse = await dio.get<Object>(
        baseUrl + '/ayah-timings',
        queryParameters: const {'all': 'true'},
      );
      final timingEnvelope = timingsResponse.data;
      if (timingEnvelope is! Map || timingEnvelope['data'] is! Map) {
        throw const FormatException('بيانات توقيت الآيات غير مكتملة.');
      }
      final timingData = timingEnvelope['data'] as Map;
      final rows = timingData['ayahs'];
      if (rows is! List) {
        throw const FormatException('لم يرجع مصدر التلاوة توقيت الآيات.');
      }

      List? selectedTiming;
      for (final row in rows) {
        if (row is List &&
            row.length >= 3 &&
            int.tryParse(row[0].toString()) == ayah) {
          selectedTiming = row;
          break;
        }
      }
      if (selectedTiming == null) {
        throw const FormatException('لا يتوفر توقيت موثّق لهذه الآية في هذه التلاوة.');
      }
      final startMs = int.tryParse(selectedTiming[1].toString());
      final endMs = int.tryParse(selectedTiming[2].toString());
      if (startMs == null || endMs == null || startMs < 0 || endMs <= startMs) {
        throw const FormatException('توقيت الآية غير صالح.');
      }

      await quranAyahStopSubscription?.cancel();
      quranAyahStopSubscription = null;
      await quranRadioPlayer.stop();
      await quranRadioPlayer.setAudioSource(
        AudioSource.uri(
          Uri.parse(audioUrl),
          tag: MediaItem(
            id: mediaId,
            album: 'تلاوات القرآن الكريم',
            title: 'سورة ' +
                quran.getSurahNameArabic(surah) +
                ' • الآية ' +
                arabicDigits(ayah),
            artist: 'محمود خليل الحصري',
          ),
        ),
      );
      await quranRadioPlayer.seek(Duration(milliseconds: startMs));

      quranAyahStopSubscription = quranRadioPlayer
          .createPositionStream(interval: const Duration(milliseconds: 160))
          .listen((position) {
        final tag = quranRadioPlayer.sequenceState.currentSource?.tag;
        if (tag is MediaItem &&
            tag.id == mediaId &&
            position.inMilliseconds >= endMs) {
          unawaited(quranRadioPlayer.pause());
          unawaited(quranAyahStopSubscription?.cancel());
          quranAyahStopSubscription = null;
        }
      });

      unawaited(quranRadioPlayer.play());
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              'استماع: سورة ' +
                  quran.getSurahNameArabic(surah) +
                  ' • الآية ' +
                  arabicDigits(ayah) +
                  ' — الحصري',
            ),
          ),
        );
      }
    } catch (error) {
      await quranAyahStopSubscription?.cancel();
      quranAyahStopSubscription = null;
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('تعذّر تشغيل الآية حالياً: ' + error.toString()),
          ),
        );
      }
    } finally {
      dio.close(force: true);
    }
  }

'''
replace_once(method_anchor, method + method_anchor, "install single-ayah playback method")
path.write_text(source, encoding="utf-8")
print("Installed long-press single-ayah playback using MP3Quran v4 ayah timings.")
