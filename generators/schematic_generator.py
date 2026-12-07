import json
import sys
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from engineering_canvas import EngineeringCanvas
from symbol_registry import SymbolRegistry
from circuit_validator import validate_circuit


class SchematicGenerator:

    def __init__(self, circuit, layout):

        validate_circuit(circuit)

        self.circuit = circuit
        self.layout = layout

        self.registry = SymbolRegistry()

        self.components = {
            c["id"]: c
            for c in circuit["components"]
        }

        self.selection = {}
        self.pin_map = {}

        size = layout.get("canvas", {})

        self.canvas = EngineeringCanvas(
            size.get("width", 1200),
            size.get("height", 800)
        )

    # =====================================
    # 01. Validate circuit and layout
    # =====================================

    def validate_layout(self):

        if self.circuit["circuit_id"] != \
                self.layout["circuit_id"]:
            raise ValueError("Circuit ID mismatch")

        nodes = set(self.circuit["nodes"])
        placed = set()

        for item in self.layout["symbols"]:

            cid = item["component_id"]
            sid = item["symbol_id"]

            if cid not in self.components:
                raise ValueError(
                    f"Unknown component: {cid}"
                )

            if cid in placed:
                raise ValueError(
                    f"Duplicate component: {cid}"
                )

            if sid not in self.registry.symbols:
                raise ValueError(
                    f"Unknown symbol: {sid}"
                )

            placed.add(cid)

        missing = set(self.components) - placed

        if missing:
            raise ValueError(
                f"Missing components: {missing}"
            )

        for wire in self.layout["connections"]:

            if wire["net_id"] not in nodes:
                raise ValueError(
                    f"Unknown net: {wire['net_id']}"
                )

            points = wire["points"]

            if len(points) < 2:
                raise ValueError("Invalid wire")

            for a, b in zip(points, points[1:]):

                if a[0] != b[0] and a[1] != b[1]:
                    raise ValueError(
                        f"Non-orthogonal wire: "
                        f"{wire['net_id']}"
                    )

        print("[PASS] Layout validation")

    # =====================================
    # 02. Draw wires
    # =====================================

    def draw_wires(self):

        for i, wire in enumerate(
            self.layout["connections"]
        ):

            element = self.canvas.wire(
                wire["points"]
            )

            element.set("id", f"WIRE_{i+1}")
            element.set(
                "data-net-id",
                wire["net_id"]
            )

    # =====================================
    # 03. Draw components
    # =====================================

    def draw_components(self):

        for item in self.layout["symbols"]:

            cid = item["component_id"]
            sid = item["symbol_id"]

            x = item["x"]
            y = item["y"]
            rotation = item.get("rotation", 0)

            group = self.registry.draw(
                self.canvas,
                sid,
                cid,
                x,
                y,
                rotation
            )

            group.set("data-component-id", cid)

            self.create_selection(
                cid, sid, group,
                x, y, rotation
            )

            self.draw_label(item)

            self.register_pins(
                cid, sid,
                x, y, rotation
            )

    # =====================================
    # 04. Component selection
    # =====================================

    def create_selection(
        self, cid, sid, group,
        x, y, rotation
    ):

        pins = self.registry.symbols[sid]["pins"]

        xs = [p[0] for p in pins.values()]
        ys = [p[1] for p in pins.values()]

        bx = min(xs + [-25]) - 12
        by = min(ys + [-25]) - 12

        bw = max(xs + [25]) - bx + 12
        bh = max(ys + [25]) - by + 12

        highlight = ET.Element("rect", {
            "class": "component-highlight",
            "x": str(bx),
            "y": str(by),
            "width": str(bw),
            "height": str(bh),
            "rx": "5",
            "fill": "#FFD54F",
            "fill-opacity": "0.30",
            "stroke": "#D4A000",
            "visibility": "hidden"
        })

        group.insert(0, highlight)

        ET.SubElement(group, "rect", {
            "class": "component-hitbox",
            "x": str(bx),
            "y": str(by),
            "width": str(bw),
            "height": str(bh),
            "fill": "transparent",
            "stroke": "none",
            "pointer-events": "all"
        })

        self.selection[cid] = {
            "component_id": cid,
            "symbol_id": sid,
            "position": [x, y],
            "rotation": rotation,
            "local_bounds": [bx, by, bw, bh]
        }

    # =====================================
    # 05. Component labels
    # =====================================

    def draw_label(self, item):

        x = item["x"]
        y = item["y"]

        dx, dy = item.get(
            "label_offset", [0, -35]
        )

        cid = item["component_id"]

        label = item.get("label", "")

        anchor = (
            "start" if dx > 0 else
            "end" if dx < 0 else
            "middle"
        )

        self.canvas.text(
            x + dx,
            y + dy - 5,
            cid,
            16,
            anchor
        )

        if label:
            self.canvas.text(
                x + dx,
                y + dy + 15,
                label,
                15,
                anchor
            )

    # =====================================
    # 06. Pin mapping
    # =====================================

    def register_pins(
        self, cid, sid,
        x, y, rotation
    ):

        component = self.components[cid]

        for pin, net in component["pins"].items():

            pos = self.registry.pin_position(
                sid, pin, x, y, rotation
            )

            self.pin_map[f"{cid}.{pin}"] = {
                "component_id": cid,
                "pin_id": pin,
                "net_id": net,
                "position": list(pos)
            }

    # =====================================
    # 07. Ground and junctions
    # =====================================

    def draw_junctions(self):

        for junction in self.layout.get(
            "junctions", []
        ):

            element = self.canvas.junction(
                *junction["position"]
            )

            element.set(
                "data-net-id",
                junction["net_id"]
            )

        for i, ground in enumerate(
            self.layout.get("grounds", [])
        ):

            group = self.registry.draw(
                self.canvas,
                "GROUND",
                f"GND_{i+1}",
                *ground["position"]
            )

            group.set(
                "data-net-id",
                ground["net_id"]
            )

    # =====================================
    # 08. Net labels
    # =====================================

    def draw_net_labels(self):

        for label in self.layout.get(
            "net_labels", []
        ):

            self.canvas.text(
                *label["position"],
                label["text"],
                16
            )

    # =====================================
    # 09. Verify pin connection
    # =====================================

    @staticmethod
    def point_on_segment(p, a, b):

        x, y = p
        ax, ay = a
        bx, by = b

        eps = 0.00001

        if abs(ax - bx) < eps:
            return (
                abs(x - ax) < eps
                and min(ay, by) - eps <= y
                <= max(ay, by) + eps
            )

        if abs(ay - by) < eps:
            return (
                abs(y - ay) < eps
                and min(ax, bx) - eps <= x
                <= max(ax, bx) + eps
            )

        return False

    def verify_connections(self):

        for key, pin in self.pin_map.items():

            connected = False

            for wire in self.layout["connections"]:

                if wire["net_id"] != pin["net_id"]:
                    continue

                points = wire["points"]

                for a, b in zip(
                    points, points[1:]
                ):

                    if self.point_on_segment(
                        pin["position"], a, b
                    ):
                        connected = True
                        break

                if connected:
                    break

            if not connected:
                raise ValueError(
                    f"Disconnected pin: {key}"
                )

            print("[CONNECTED]", key)

        print("[PASS] All pins touch assigned nets")

    # =====================================
    # 10. Generate files
    # =====================================

    def generate(self, output):

        self.validate_layout()

        self.draw_wires()
        self.draw_components()

        self.verify_connections()

        self.draw_junctions()
        self.draw_net_labels()

        output = Path(output)
        output.mkdir(parents=True, exist_ok=True)

        self.canvas.save(
            output / "schematic.svg"
        )

        (output / "selection.json").write_text(
            json.dumps(
                self.selection,
                indent=2,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        (output / "pin_map.json").write_text(
            json.dumps(
                self.pin_map,
                indent=2,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        print("=" * 50)
        print("CIRCUIT:", self.circuit["circuit_id"])
        print("COMPONENTS:", len(self.components))
        print("PINS:", len(self.pin_map))
        print("SCHEMATIC GENERATION COMPLETE")


if __name__ == "__main__":

    if len(sys.argv) != 4:
        raise SystemExit(
            "Usage: python schematic_generator.py "
            "CIRCUIT_JSON LAYOUT_JSON OUTPUT_DIR"
        )

    circuit = json.loads(
        Path(sys.argv[1]).read_text(
            encoding="utf-8"
        )
    )

    layout = json.loads(
        Path(sys.argv[2]).read_text(
            encoding="utf-8"
        )
    )

    generator = SchematicGenerator(
        circuit, layout
    )

    generator.generate(sys.argv[3])
