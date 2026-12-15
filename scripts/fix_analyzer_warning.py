from pathlib import Path

path = Path("lib/main.dart")
source = path.read_text(encoding="utf-8")
start = source.index("class _AlphabetAudioCardState")
end = source.index("class FirdawsClassPage", start)
section = source[start:end]
line = "    final colors = Theme.of(context).colorScheme;\n"
if section.count(line) != 1:
    raise SystemExit("Expected one unused color-scheme variable in the audio widget")
section = section.replace(line, "", 1)
path.write_text(source[:start] + section + source[end:], encoding="utf-8")
print("Removed the unused local variable from the letter-audio widget.")
