from pathlib import Path
import base64
import gzip

payload_path = Path("scripts/install_shia_tafsir_offline.py.gz.b64")
payload = payload_path.read_text(encoding="ascii").strip()
source = gzip.decompress(base64.b64decode(payload))
exec(compile(source, "scripts/install_shia_tafsir_offline.py", "exec"), {"__name__": "__main__"})
