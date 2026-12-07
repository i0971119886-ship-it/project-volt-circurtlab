import xml.etree.ElementTree as ET
import json
import math
from pathlib import Path

source = Path("library/symbols_engineering")
output = Path("schematic/engineering/digital_symbols.svg")

index = json.loads(
    (source / "digital_index.json").read_text()
)

cols = 4
cw, ch = 320, 420

width = cols * cw
height = math.ceil(len(index) / cols) * ch + 60

root = ET.Element("svg", {
    "xmlns": "http://www.w3.org/2000/svg",
    "width": str(width),
    "height": str(height),
    "viewBox": f"0 0 {width} {height}"
})

ET.SubElement(root, "rect", {
    "width": str(width),
    "height": str(height),
    "fill": "white"
})

for i, entry in enumerate(index):

    name = entry["symbol_id"]

    data = json.loads(
        (source / f"{name}.json").read_text()
    )

    x = i % cols * cw
    y = i // cols * ch + 50

    bx, by, bw, bh = data["highlight_bounds"]

    scale = min(
        1,
        (cw - 30) / bw,
        (ch - 60) / bh
    )

    tx = x + cw / 2 - (bx + bw / 2) * scale
    ty = y + (ch - 45) / 2 - (by + bh / 2) * scale

    g = ET.SubElement(root, "g", {
        "transform": f"translate({tx},{ty}) scale({scale})",
        "stroke": "#111111",
        "stroke-width": "1.6",
        "fill": "none"
    })

    for item in data["geometry"]:

        attrs = {
            k: str(v)
            for k, v in item.items()
            if k not in {"type", "value"}
        }

        el = ET.SubElement(
            g, item["type"], attrs
        )

        if "value" in item:
            el.text = item["value"]

    label = ET.SubElement(root, "text", {
        "x": str(x + cw / 2),
        "y": str(y + ch - 15),
        "text-anchor": "middle",
        "font-size": "16",
        "font-family": "serif",
        "fill": "#111111"
    })

    label.text = name

output.parent.mkdir(parents=True, exist_ok=True)

ET.ElementTree(root).write(
    output,
    encoding="utf-8",
    xml_declaration=True
)

print("[SVG GENERATED]", output)
print("SYMBOLS:", len(index))
