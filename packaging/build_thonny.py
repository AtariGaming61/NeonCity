"""Build the single-file Thonny version and its copy page."""
import base64
import io
import json
from pathlib import Path
import textwrap
import zipfile

ROOT = Path(__file__).resolve().parent.parent
buffer = io.BytesIO()
files = [ROOT / name for name in ("main.py", "settings.py", "shaders.py", "world_generator.py", "windows_launcher.py")]
files += sorted(p for p in (ROOT / "web").rglob("*") if p.is_file())
with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for path in files:
        archive.write(path, path.relative_to(ROOT).as_posix())
payload = base64.b85encode(buffer.getvalue()).decode("ascii")
header = '''# Neon City - Thonny tek dosya sürümü
import base64
import io
import sys
import tempfile
import zipfile

def baslat():
    with tempfile.TemporaryDirectory(prefix="neoncity_") as klasor:
        with zipfile.ZipFile(io.BytesIO(base64.b85decode(VERI))) as arsiv:
            arsiv.extractall(klasor)
        sys.path.insert(0, klasor)
        try:
            import windows_launcher
            if "--smoke-test" in sys.argv[1:]:
                windows_launcher.smoke_test()
                print("Test başarılı.")
            else:
                windows_launcher.main.main()
        finally:
            sys.path.remove(klasor)

VERI = (
'''
source = header + "".join("    " + repr(line) + "\n" for line in textwrap.wrap(payload, 100, break_on_hyphens=False))
source += ')\n\nif __name__ == "__main__":\n    baslat()\n'
(ROOT / "NeonCity_TekDosya.py").write_text(source, encoding="utf-8")
data = json.dumps(source, ensure_ascii=True).replace("<", "\\u003c")
page = """<!doctype html><html lang="tr"><meta charset="utf-8">
<title>Neon City kodunu kopyala</title>
<style>body{font:18px system-ui;background:#101827;color:#eee;max-width:650px;margin:12vh auto;padding:24px}button{font:inherit;background:#51e2b0;color:#101827;border:0;border-radius:12px;padding:16px 24px;cursor:pointer}textarea{width:100%;height:180px}</style>
<h1>Neon City</h1><button id="copy">Kodun tamamını kopyala</button>
<p id="result" role="status">Düğmeye bas, ardından Thonny'de Ctrl+V yap.</p>
<textarea id="source" hidden readonly></textarea><script>
const source = """ + data + """;
const box = document.getElementById('source');
const result = document.getElementById('result');
box.value = source;
document.getElementById('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(source);
    result.textContent = 'Kopyalandı. Thonny’de Ctrl+V yap.';
  } catch (_) {
    box.hidden = false; box.focus(); box.select();
    if (document.execCommand('copy')) {
      box.hidden = true; result.textContent = 'Kopyalandı. Thonny’de Ctrl+V yap.';
    } else result.textContent = 'Seçili metni Ctrl+C ile kopyala.';
  }
};
</script></html>"""
(ROOT / "NeonCity_Kopyala.html").write_text(page, encoding="utf-8")
