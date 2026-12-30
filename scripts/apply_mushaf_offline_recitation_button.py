from pathlib import Path

root = Path(".")
mushaf_path = root / "lib/widgets/mushaf_page.dart"
recitation_path = root / "lib/recitation_tracking_page.dart"

mushaf = mushaf_path.read_text(encoding="utf-8")
logo_start = "                                Positioned(\n                                  top: -25,\n                                  left: 0,\n                                  right: 0,\n                                  child: Center(\n                                    child: Container(\n                                      width: 66,"
logo_end = "                                Positioned(\n                                  top: 7,\n                                  left: 8,\n                                  child: Material("
if logo_start in mushaf:
    start = mushaf.index(logo_start)
    end = mushaf.find(logo_end, start)
    if end < 0:
        raise SystemExit("Could not isolate the Mushaf top-logo widget safely")
    mushaf = mushaf[:start] + mushaf[end:]
elif "ap_icon.png" in mushaf:
    raise SystemExit("Unexpected Mushaf logo markup; refusing a broad removal")
if "ap_icon.png" in mushaf:
    raise SystemExit("Mushaf logo asset reference remains after cleanup")

button_marker = "                  SliderTheme(\n"
button = """                  if (widget.onRecitation != null)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 4),
                      child: SizedBox(
                        width: double.infinity,
                        height: 42,
                        child: FilledButton.icon(
                          onPressed: widget.onRecitation,
                          icon: const Icon(Icons.mic_rounded, size: 19),
                          label: const Text(
                            'استمع وصحّح تلاوتي دون إنترنت',
                            style: TextStyle(fontWeight: FontWeight.w700),
                          ),
                        ),
                      ),
                    ),
"""
if "استمع وصحّح تلاوتي دون إنترنت" not in mushaf:
    if mushaf.count(button_marker) != 1:
        raise SystemExit("Could not identify the unique Mushaf footer insertion point")
    mushaf = mushaf.replace(button_marker, button + button_marker, 1)
if mushaf.count("استمع وصحّح تلاوتي دون إنترنت") != 1:
    raise SystemExit("Mushaf offline-recitation button is missing or duplicated")
mushaf_path.write_text(mushaf, encoding="utf-8")

recitation = recitation_path.read_text(encoding="utf-8")
if "package:flutter/services.dart" not in recitation:
    recitation = recitation.replace(
        "import 'package:flutter/material.dart';\n",
        "import 'package:flutter/material.dart';\nimport 'package:flutter/services.dart';\n",
        1,
    )

old_toggle = """  Future<void> _toggleRecording() async {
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
"""
new_toggle = """  Future<void> _toggleRecording() async {
    if (_recording) {
      await _stopRecording();
      return;
    }
    if (!_engineReady) {
      await _initializeEngine();
      if (!mounted || !_engineReady) return;
    }
    await _startRecording();
  }
"""
if old_toggle in recitation:
    recitation = recitation.replace(old_toggle, new_toggle, 1)
elif new_toggle not in recitation:
    raise SystemExit("Could not safely update first-tap recording initialization")

if "_lastAudibleAlert" not in recitation:
    field_marker = "  int _segmentIndex = 0;\n"
    if recitation.count(field_marker) != 1:
        raise SystemExit("Could not identify recitation state fields")
    recitation = recitation.replace(
        field_marker,
        field_marker + "  DateTime? _lastAudibleAlert;\n",
        1,
    )

handler_marker = "    final hasTajweedIssue = event.tajweedErrors?.isNotEmpty ?? false;\n"
alert_method = """  void _alertRecitationError() {
    final now = DateTime.now();
    if (_lastAudibleAlert != null &&
        now.difference(_lastAudibleAlert!) < const Duration(milliseconds: 900)) {
      return;
    }
    _lastAudibleAlert = now;
    unawaited(HapticFeedback.mediumImpact());
    unawaited(SystemSound.play(SystemSoundType.alert));
  }

"""
if "void _alertRecitationError()" not in recitation:
    if recitation.count(handler_marker) != 1:
        raise SystemExit("Could not locate the unique word-match error handler")
    recitation = recitation.replace(handler_marker, alert_method + handler_marker, 1)
if "    final status = isError ? _WordStatus.error : _WordStatus.correct;\n" in recitation:
    recitation = recitation.replace(
        "    final status = isError ? _WordStatus.error : _WordStatus.correct;\n",
        "    final status = isError ? _WordStatus.error : _WordStatus.correct;\n"
        "    if (isError) _alertRecitationError();\n",
        1,
    )
elif "    if (isError) _alertRecitationError();\n" not in recitation:
    raise SystemExit("Could not add audible alert to error classification")

recitation_path.write_text(recitation, encoding="utf-8")
print("MUSHAF_LOGO_REMOVED")
print("OFFLINE_RECITATION_BUTTON_ADDED")
print("FIRST_TAP_STARTS_LOCAL_LISTENING")
print("RECITATION_ERROR_AUDIO_AND_HAPTIC_ALERT_ADDED")
