from pathlib import Path
root = Path(__file__).resolve().parent
html = (root / "index.html").read_text(encoding="utf-8")
if ')WEBPAGE"' in html:
    raise ValueError("Raw-string delimiter collision")
header = '#pragma once\nconst char PAGE[] PROGMEM = R"WEBPAGE(\n' + html + ')WEBPAGE";\n'
(root / "04_html_esp32" / "page.h").write_text(header, encoding="utf-8")
print("Created 04_html_esp32/page.h")
