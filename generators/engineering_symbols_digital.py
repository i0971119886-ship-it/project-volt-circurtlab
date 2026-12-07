import math
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from engineering_canvas import EngineeringCanvas

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "library/symbols_engineering"

DIGITAL_SYMBOLS = {}


# ==========================================
# 01. COMMON HELPERS
# ==========================================

def save_definition(name, pins, bounds, category):
    DIGITAL_SYMBOLS[name] = {
        "symbol_id": name,
        "category": category,
        "origin": [0, 0],
        "pins": pins,
        "highlight_bounds": bounds
    }


def add_metadata(group, symbol_id, pins, bounds):
    group.set("data-symbol-id", symbol_id)
    group.set("data-pins", json.dumps(pins))
    group.set("data-highlight-bounds", json.dumps(bounds))


# ==========================================
# 02. PARAMETRIC IC
# ==========================================

def integrated_circuit(
    c, cid, x, y,
    pin_count=8,
    label="IC",
    pin_names=None,
    rotation=0,
    symbol_id=None
):
    if pin_count < 2 or pin_count % 2:
        raise ValueError("IC pin count must be even")

    pin_names = pin_names or {}
    symbol_id = symbol_id or f"IC_{pin_count}PIN"

    g = c.group(cid, x, y, rotation)

    rows = pin_count // 2
    spacing = 24

    half_w = 85
    half_h = max(40, (rows - 1) * spacing / 2 + 20)

    lead = 30
    pins = {}

    c.rect(
        -half_w, -half_h,
        half_w * 2, half_h * 2,
        g
    )

    for i in range(rows):

        py = (i - (rows - 1) / 2) * spacing

        left = str(i + 1)
        right = str(pin_count - i)

        lx = -half_w - lead
        rx = half_w + lead

        pins[left] = [lx, py]
        pins[right] = [rx, py]

        c.line(lx, py, -half_w, py, g)
        c.line(half_w, py, rx, py, g)

        c.text(
            -half_w + 5,
            py - 5,
            left,
            12,
            "start",
            g
        )

        c.text(
            half_w - 5,
            py - 5,
            right,
            12,
            "end",
            g
        )

        if left in pin_names:
            c.text(
                -half_w + 5,
                py + 8,
                pin_names[left],
                10,
                "start",
                g
            )

        if right in pin_names:
            c.text(
                half_w - 5,
                py + 8,
                pin_names[right],
                10,
                "end",
                g
            )

    c.text(0, 5, label, 15, parent=g)

    bounds = [
        -half_w - lead - 10,
        -half_h - 10,
        2 * (half_w + lead + 10),
        2 * half_h + 20
    ]

    add_metadata(g, symbol_id, pins, bounds)
    save_definition(symbol_id, pins, bounds, "ic")

    return g


# ==========================================
# 03. SPECIFIC IC PIN DEFINITIONS
# ==========================================

IC_MODELS = {
    "LM358": (
        8,
        {
            "1": "OUT A",
            "2": "IN A-",
            "3": "IN A+",
            "4": "V-",
            "5": "IN B+",
            "6": "IN B-",
            "7": "OUT B",
            "8": "V+"
        }
    ),

    "LM393": (
        8,
        {
            "1": "OUT A",
            "2": "IN A-",
            "3": "IN A+",
            "4": "GND",
            "5": "IN B+",
            "6": "IN B-",
            "7": "OUT B",
            "8": "VCC"
        }
    ),

    "74HC00": (
        14,
        {
            "1": "1A", "2": "1B", "3": "1Y",
            "4": "2A", "5": "2B", "6": "2Y",
            "7": "GND",
            "8": "3Y", "9": "3A", "10": "3B",
            "11": "4Y", "12": "4A", "13": "4B",
            "14": "VCC"
        }
    ),

    "74HC04": (
        14,
        {
            "1": "1A", "2": "1Y",
            "3": "2A", "4": "2Y",
            "5": "3A", "6": "3Y",
            "7": "GND",
            "8": "4Y", "9": "4A",
            "10": "5Y", "11": "5A",
            "12": "6Y", "13": "6A",
            "14": "VCC"
        }
    )
}

IC_MODELS["74HC08"] = (
    14, dict(IC_MODELS["74HC00"][1])
)

IC_MODELS["74HC32"] = (
    14, dict(IC_MODELS["74HC00"][1])
)


def specific_ic(c, cid, x, y, model, rotation=0):

    count, names = IC_MODELS[model]

    return integrated_circuit(
        c, cid, x, y,
        pin_count=count,
        label=model,
        pin_names=names,
        rotation=rotation,
        symbol_id=model
    )


# ==========================================
# 04. LOGIC GATES
# ==========================================

def logic_gate(c, cid, x, y, kind, rotation=0):

    kind = kind.upper()

    allowed = {
        "AND", "OR", "NOT",
        "NAND", "NOR",
        "XOR", "XNOR", "BUFFER"
    }

    if kind not in allowed:
        raise ValueError(f"Unknown gate: {kind}")

    g = c.group(cid, x, y, rotation)

    invert = kind in {
        "NAND", "NOR", "XNOR", "NOT"
    }

    pins = {
        "A": [-80, -18],
        "B": [-80, 18],
        "Y": [80, 0]
    }

    # AND / NAND

    if kind in {"AND", "NAND"}:

        c.path(
            "M -35 -35 H 0 "
            "A 35 35 0 0 1 0 35 "
            "H -35 Z",
            g
        )

        c.line(-80, -18, -35, -18, g)
        c.line(-80, 18, -35, 18, g)

        output = 35

    # NOT / BUFFER

    elif kind in {"NOT", "BUFFER"}:

        pins = {
            "A": [-80, 0],
            "Y": [80, 0]
        }

        c.path(
            "M -35 -35 V 35 L 35 0 Z",
            g
        )

        c.line(-80, 0, -35, 0, g)

        output = 35

    # OR / NOR / XOR / XNOR

    else:

        c.path(
            "M -35 -35 "
            "Q 12 -38 42 0 "
            "Q 12 38 -35 35 "
            "Q -10 0 -35 -35 Z",
            g
        )

        # Calculate exact intersection of
        # input lead with quadratic rear curve.

        t = (35 - 18) / 70
        rear_x = -35 + 50 * t * (1 - t)

        if kind in {"XOR", "XNOR"}:

            c.path(
                "M -45 -35 Q -20 0 -45 35",
                g
            )

            rear_x -= 10

        c.line(-80, -18, rear_x, -18, g)
        c.line(-80, 18, rear_x, 18, g)

        output = 42

    # Inverting output bubble

    if invert:
        c.circle(output + 5, 0, 5, parent=g)
        c.line(output + 10, 0, 80, 0, g)

    else:
        c.line(output, 0, 80, 0, g)

    bounds = [-90, -45, 180, 90]

    add_metadata(g, kind, pins, bounds)
    save_definition(kind, pins, bounds, "logic")

    return g


# ==========================================
# 05. FLIP-FLOPS
# ==========================================

def flipflop(c, cid, x, y, kind="D", rotation=0):

    kind = kind.upper()

    if kind not in {"D", "JK", "SR", "T"}:
        raise ValueError("Invalid flip-flop")

    g = c.group(cid, x, y, rotation)

    c.rect(-60, -65, 120, 130, g)

    pins = {
        "Q": [90, -30],
        "QBAR": [90, 30]
    }

    # Outputs

    c.line(60, -30, 90, -30, g)
    c.line(60, 30, 90, 30, g)

    c.text(46, -25, "Q", 14, parent=g)
    c.text(46, 35, "Q̅", 14, parent=g)

    # Data inputs

    if kind in {"D", "T"}:

        pins[kind] = [-90, -30]

        c.line(-90, -30, -60, -30, g)
        c.text(-46, -25, kind, 14, parent=g)

    else:

        inputs = ["J", "K"] if kind == "JK" else ["S", "R"]

        for name, py in zip(inputs, [-30, 0]):

            pins[name] = [-90, py]

            c.line(-90, py, -60, py, g)
            c.text(-46, py + 5, name, 14, parent=g)

    # Clock input: SR variant is clocked SR.

    pins["CLK"] = [-90, 35]

    c.line(-90, 35, -60, 35, g)

    c.path(
        "M -60 27 L -49 35 L -60 43",
        g
    )

    c.text(-35, 40, "CLK", 10, parent=g)

    c.text(
        0, -45,
        kind + "-FF",
        15,
        parent=g
    )

    name = kind + "_FLIPFLOP"
    bounds = [-100, -75, 200, 150]

    add_metadata(g, name, pins, bounds)
    save_definition(name, pins, bounds, "logic")

    return g


# ==========================================
# 06. EXPORT SVG AND JSON
# ==========================================

def export_symbol(name, draw_function):

    canvas = EngineeringCanvas(1000, 1100)

    group = draw_function(canvas)

    definition = DIGITAL_SYMBOLS[name]

    # Standalone symbol, local coordinates
    group.set("transform", "translate(0,0)")

    geometry = []

    for child in group:

        item = {
            "type": child.tag.split("}")[-1],
            **child.attrib
        }

        if child.text:
            item["value"] = child.text

        geometry.append(item)

    definition["geometry"] = geometry

    OUTPUT.mkdir(parents=True, exist_ok=True)

    json_path = OUTPUT / f"{name}.json"

    json_path.write_text(
        json.dumps(
            definition,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    bx, by, bw, bh = definition["highlight_bounds"]

    svg = ET.Element("svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "viewBox": f"{bx} {by} {bw} {bh}"
    })

    svg.append(group)

    ET.ElementTree(svg).write(
        OUTPUT / f"{name}.svg",
        encoding="utf-8",
        xml_declaration=True
    )

    print("[CREATED]", name)


# ==========================================
# 07. GENERATE ALL NEW SYMBOLS
# ==========================================

def generate_all():

    counts = [
        4, 6, 8, 14, 16, 18, 20,
        24, 28, 32, 40, 48, 64
    ]

    for count in counts:

        name = f"IC_{count}PIN"

        export_symbol(
            name,
            lambda c, n=count: integrated_circuit(
                c, "IC", 0, 0,
                pin_count=n,
                label=f"IC-{n}"
            )
        )

    for model in IC_MODELS:

        export_symbol(
            model,
            lambda c, m=model: specific_ic(
                c, "IC", 0, 0, m
            )
        )

    for kind in [
        "AND", "OR", "NOT", "NAND",
        "NOR", "XOR", "XNOR", "BUFFER"
    ]:

        export_symbol(
            kind,
            lambda c, k=kind: logic_gate(
                c, "GATE", 0, 0, k
            )
        )

    for kind in ["D", "JK", "SR", "T"]:

        export_symbol(
            kind + "_FLIPFLOP",
            lambda c, k=kind: flipflop(
                c, "FF", 0, 0, k
            )
        )

    index = [
        {
            "symbol_id": name,
            "category": data["category"],
            "pin_count": len(data["pins"])
        }
        for name, data in DIGITAL_SYMBOLS.items()
    ]

    (OUTPUT / "digital_index.json").write_text(
        json.dumps(index, indent=2),
        encoding="utf-8"
    )

    print("=" * 50)
    print("DIGITAL SYMBOLS:", len(DIGITAL_SYMBOLS))
    print("DIGITAL LIBRARY COMPLETE")


# ==========================================
# 08. VALIDATION
# ==========================================

def validate():

    assert len(DIGITAL_SYMBOLS) == 31

    for n in [
        4, 6, 8, 14, 16, 18, 20,
        24, 28, 32, 40, 48, 64
    ]:

        symbol = DIGITAL_SYMBOLS[f"IC_{n}PIN"]

        assert len(symbol["pins"]) == n

        assert set(symbol["pins"]) == {
            str(i) for i in range(1, n + 1)
        }

    print("[PASS] IC pin counts")
    print("[PASS] Digital symbol count")


if __name__ == "__main__":
    generate_all()
    validate()
