#!/usr/bin/env python3
"""
Regenera dorsales.json y actualiza index.html leyendo todas las imágenes en fotos/.
Uso:
  python3 actualizar.py
Si agregas o reemplazas una foto en fotos/ (ej. fotos/310.jpg), ejecuta este script
y la galería quedará actualizada y lista para volver a subir a Netlify Drop.
"""
import json
import os
import re

DIR = os.path.dirname(os.path.abspath(__file__))
FOTOS_DIR = os.path.join(DIR, "fotos")
JSON_PATH = os.path.join(DIR, "dorsales.json")
HTML_PATH = os.path.join(DIR, "index.html")

prev = {}
if os.path.exists(JSON_PATH):
    with open(JSON_PATH, encoding="utf-8") as fh:
        for item in json.load(fh):
            prev[str(item["dorsal"])] = item

items = []
for fn in os.listdir(FOTOS_DIR):
    if fn.startswith(".") or not fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
        continue
    dorsal = os.path.splitext(fn)[0]
    old = prev.get(dorsal, {})
    items.append(
        {
            "dorsal": dorsal,
            "foto": f"fotos/{fn}",
            "total_fotos": old.get("total_fotos", 0),
            "nota": old.get("nota", ""),
        }
    )

items.sort(key=lambda x: (0, int(x["dorsal"])) if x["dorsal"].isdigit() else (1, x["dorsal"]))

with open(JSON_PATH, "w", encoding="utf-8") as fh:
    json.dump(items, fh, indent=2, ensure_ascii=False)

with open(HTML_PATH, encoding="utf-8") as fh:
    html = fh.read()

data_js = "const DORSALES = " + json.dumps(items, ensure_ascii=False) + ";"
html_new = re.sub(
    r"/\* DATA_START \*/.*?/\* DATA_END \*/",
    f"/* DATA_START */\n    {data_js}\n    /* DATA_END */",
    html,
    flags=re.S,
)
with open(HTML_PATH, "w", encoding="utf-8") as fh:
    fh.write(html_new)

print(f"Actualizado: {len(items)} dorsales en dorsales.json e index.html")
