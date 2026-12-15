from pathlib import Path

# Update the visible brand in the restored Flutter source without touching Quran text/data.
for path in Path("lib").rglob("*.dart"):
    source = path.read_text(encoding="utf-8")
    updated = (source
        .replace("سَنَا الآيَات", "القرآن صديقي")
        .replace("سنا الآيات", "القرآن صديقي")
        .replace("Sana Al-Ayat", "My Quran Friend")
        .replace("Sana Alayat", "My Quran Friend"))
    if updated != source:
        path.write_text(updated, encoding="utf-8")

print("Updated Flutter app branding.")
