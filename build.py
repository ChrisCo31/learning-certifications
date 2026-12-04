"""Inject questions.json into template.html -> index.html (single self-contained page)."""
import json
from pathlib import Path

here = Path(__file__).parent
data = json.loads((here / "questions.json").read_text(encoding="utf-8"))
blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
html = (here / "template.html").read_text(encoding="utf-8").replace("/*__DATA__*/null", blob)
(here / "index.html").write_text(html, encoding="utf-8")
print("index.html", len(html), "bytes")
