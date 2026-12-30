from pathlib import Path

path = Path("lib/main.dart")
source = path.read_text(encoding="utf-8")
old = "0xFF1C5969"
count = source.count(old)
if count == 0:
    raise SystemExit("Expected legacy dark-card color was not found")
path.write_text(source.replace(old, "0xFF123E50"), encoding="utf-8")
print(f"Updated {count} dark-theme/card color values to the petrol palette.")
