from pathlib import Path

path = Path("lib/main.dart")
source = path.read_text(encoding="utf-8")
start_marker = "  Widget _card(\n"
end_marker = "\n}\n\nclass _QuizQuestion"
if source.count(start_marker) != 1 or source.count(end_marker) != 1:
    raise SystemExit("Could not uniquely locate obsolete Home helper methods")
start = source.index(start_marker)
end = source.index(end_marker, start)
source = source[:start] + source[end + 1:]
path.write_text(source, encoding="utf-8")
print("Removed obsolete Home-only helper methods no longer referenced by the new design.")
