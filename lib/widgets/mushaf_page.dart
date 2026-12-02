import 'package:flutter/material.dart';
import 'package:qcf_quran/qcf_quran.dart' as qcf;

List<String> qcfPageLines(int page) {
  if (page < 1 || page > 604) throw RangeError.range(page, 1, 604, 'page');
  final buffer = StringBuffer();
  for (final rawRange in qcf.getPageData(page)) {
    final range = rawRange as Map;
    final surah = int.parse(range['surah'].toString());
    final first = int.parse(range['start'].toString());
    final last = int.parse(range['end'].toString());
    for (var verse = first; verse <= last; verse++) {
      buffer.write(qcf.getVerseQCF(surah, verse, verseEndSymbol: true));
    }
  }
  return List<String>.unmodifiable(
    buffer.toString().split('\n').where((line) => line.isNotEmpty),
  );
}

class MushafPage extends StatefulWidget {
  const MushafPage({
    super.key, required this.lines, required this.page,
    required this.onPage, required this.onDone, required this.onSettings,
    required this.theme, this.sp = 1.0, this.isDone = false,
    this.extraControls, this.onVerseTap, this.onVerseLongPress,
    this.frameColor,
  }) : assert(page >= 1 && page <= 604);

  final List<String> lines;
  final int page;
  final ValueChanged<int> onPage;
  final VoidCallback onDone;
  final VoidCallback onSettings;
  final qcf.QcfThemeData theme;
  final Color? frameColor;
  final double sp;
  final bool isDone;
  final Widget? extraControls;
  final void Function(int surah, int verse)? onVerseTap;
  final void Function(int surah, int verse)? onVerseLongPress;

  @override
  State<MushafPage> createState() => _MushafPageState();
}

class _MushafPageState extends State<MushafPage> {
  late final PageController _pageController;
  late int _sliderPage;
  late int _lastNotifiedPage;
  bool _dragging = false;

  static String _digits(int n) => n.toString().replaceAllMapped(
    RegExp(r'[0-9]'), (m) => '٠١٢٣٤٥٦٧٨٩'[int.parse(m[0]!)],
  );

  @override
  void initState() {
    super.initState();
    _sliderPage = widget.page;
    _lastNotifiedPage = widget.page;
    _pageController = PageController(initialPage: widget.page - 1);
  }

  @override
  void didUpdateWidget(covariant MushafPage oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.page != widget.page) {
      _sliderPage = widget.page;
      _lastNotifiedPage = widget.page;
      _dragging = false;
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted || !_pageController.hasClients) return;
        if (_pageController.page?.round() != widget.page - 1) {
          _pageController.jumpToPage(widget.page - 1);
        }
      });
    }
  }

  @override
  void dispose() { _pageController.dispose(); super.dispose(); }

  void _notify(int page) {
    if (page == _lastNotifiedPage) return;
    _lastNotifiedPage = page;
    widget.onPage(page);
  }

  void _pageChanged(int page) {
    if (!mounted) return;
    setState(() { _sliderPage = page; _dragging = false; });
    _notify(page);
  }

  void _commit(double value) {
    final target = value.round().clamp(1, 604).toInt();
    setState(() { _sliderPage = target; _dragging = false; });
    if (_pageController.hasClients) _pageController.jumpToPage(target - 1);
    _notify(target);
  }

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Directionality(
      textDirection: TextDirection.rtl,
      child: Column(children: [
        Expanded(child: Stack(fit: StackFit.expand, children: [
          qcf.PageviewQuran(
            controller: _pageController,
            initialPageNumber: widget.page,
            sp: widget.sp,
            theme: widget.theme,
            onPageChanged: _pageChanged,
            onTap: widget.onVerseTap,
            onLongPress: widget.onVerseLongPress,
          ),
          Positioned.fill(child: IgnorePointer(child: CustomPaint(
            painter: MushafFramePainter(primary: colors.primary, secondary: widget.frameColor ?? colors.secondary),
          ))),
          Positioned(top: 5, left: 5, child: Material(
            color: Colors.black, shape: const CircleBorder(),
            child: InkWell(
              customBorder: const CircleBorder(),
              onTap: widget.onSettings,
              child: const SizedBox(width: 36, height: 36,
                child: Icon(Icons.settings, color: Colors.white, size: 18)),
            ),
          )),
        ])),
        SafeArea(top: false, child: Padding(
          padding: const EdgeInsets.fromLTRB(12, 2, 12, 6),
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            if (_dragging) Padding(
              padding: const EdgeInsets.only(bottom: 1),
              child: Text('صفحة \${_digits(_sliderPage)}',
                style: TextStyle(color: colors.onSurface, fontWeight: FontWeight.bold, fontSize: 13)),
            ),
            SliderTheme(data: SliderTheme.of(context).copyWith(
              trackHeight: 7,
              activeTrackColor: Colors.green,
              inactiveTrackColor: Colors.green.withOpacity(0.24),
              thumbColor: Colors.green,
              overlayColor: Colors.green.withOpacity(0.14),
              thumbShape: const RoundSliderThumbShape(enabledThumbRadius: 5),
              overlayShape: const RoundSliderOverlayShape(overlayRadius: 12),
              trackShape: const RoundedRectSliderTrackShape(),
              showValueIndicator: ShowValueIndicator.never,
            ), child: Slider(
              min: 1, max: 604, divisions: 603, value: _sliderPage.toDouble(),
              onChangeStart: (_) => setState(() { _dragging = true; _sliderPage = widget.page; }),
              onChanged: (v) => setState(() { _dragging = true; _sliderPage = v.round(); }),
              onChangeEnd: _commit,
            )),
            Text('صفحة \${_digits(widget.page)} من ٦٠٤',
              style: TextStyle(color: colors.onSurface, fontSize: 12, fontWeight: FontWeight.w600)),
            if (widget.extraControls != null) widget.extraControls!,
            const SizedBox(height: 4),
            SizedBox(width: 220, height: 48, child: OutlinedButton(
              onPressed: widget.onDone,
              style: OutlinedButton.styleFrom(
                foregroundColor: colors.onSurface,
                side: BorderSide(color: colors.secondary, width: 1.4),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                padding: EdgeInsets.zero,
              ),
              child: Text(widget.isDone ? 'أتممت القراءة ✓' : 'أتممت القراءة',
                style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            )),
          ]),
        )),
      ]),
    );
  }
}

class MushafFramePainter extends CustomPainter {
  const MushafFramePainter({required this.primary, required this.secondary});
  final Color primary;
  final Color secondary;

  void _diamond(Canvas canvas, Offset center, Paint paint) {
    const r = 4.0;
    final path = Path()
      ..moveTo(center.dx, center.dy-r)..lineTo(center.dx+r, center.dy)
      ..lineTo(center.dx, center.dy+r)..lineTo(center.dx-r, center.dy)..close();
    canvas.drawPath(path, paint);
  }

  @override
  void paint(Canvas canvas, Size size) {
    const inset = 7.0;
    final outer = Paint()..color = secondary..style = PaintingStyle.stroke..strokeWidth = 1.3;
    final inner = Paint()..color = primary..style = PaintingStyle.stroke..strokeWidth = 1.5;
    canvas.drawRect(Rect.fromLTWH(inset, inset, size.width-inset*2, size.height-inset*2), outer);
    canvas.drawRect(Rect.fromLTWH(inset+3, inset+3, size.width-(inset+3)*2, size.height-(inset+3)*2), inner);
    final ornament = Paint()..color = primary..style = PaintingStyle.stroke..strokeWidth = 1.2;
    final gold = Paint()..color = secondary..style = PaintingStyle.stroke..strokeWidth = 0.9;
    for (double x=8; x<size.width-8; x+=13) {
      _diamond(canvas, Offset(x,5), ornament);
      _diamond(canvas, Offset(x,size.height-5), ornament);
    }
    for (double y=8; y<size.height-8; y+=13) {
      _diamond(canvas, Offset(5,y), ornament);
      _diamond(canvas, Offset(size.width-5,y), ornament);
    }
    for (double x=8; x<size.width-8; x+=26) {
      canvas.drawCircle(Offset(x,5), 1.4, gold);
      canvas.drawCircle(Offset(x,size.height-5), 1.4, gold);
    }
  }

  @override
  bool shouldRepaint(covariant MushafFramePainter old) =>
    old.primary != primary || old.secondary != secondary;
}
