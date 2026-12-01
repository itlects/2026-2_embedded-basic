from pathlib import Path
root=Path(__file__).resolve().parent
html=(root/"index.html").read_text(encoding="utf-8")
if ')WEBPAGE"' in html: raise ValueError("Raw string delimiter collision")
(root/"06_wifi_mini"/"page.h").write_text('#pragma once\nconst char PAGE[] PROGMEM = R"WEBPAGE(\n'+html+')WEBPAGE";\n',encoding="utf-8")
print("page.h generated")
