import json
import sys
import math
import re
from pathlib import Path


class NetlistGenerator:

    def __init__(self, circuit):
        self.circuit = circuit
        self.lines = []
        self.used_ids = set()

    def node(self, name):
        if not re.fullmatch(r"[A-Za-z0-9_]+", name):
            raise ValueError(f"Invalid node: {name}")

        if name not in self.circuit["nodes"]:
            raise ValueError(f"Unknown node: {name}")

        return name

    def number(self, value):
        value = float(value)

        if not math.isfinite(value):
            raise ValueError("Invalid numeric value")

        return format(value, ".12g")

    def positive(self, value):
        if float(value) <= 0:
            raise ValueError("Value must be positive")

        return self.number(value)

    def component_line(self, component):

        cid = component["id"]
        kind = component["type"].lower()
        pins = component["pins"]
        params = component["parameters"]

        prefixes = {
            "resistor": "R",
            "capacitor": "C",
            "inductor": "L",
            "voltage_source": "V",
            "current_source": "I",
            "diode": "D",
            "npn": "Q",
            "pnp": "Q",
            "nmos": "M",
            "pmos": "M"
        }

        if kind not in prefixes:
            raise ValueError(
                f"Unsupported component: {cid} ({kind})"
            )

        prefix = prefixes[kind]

        if not cid.upper().startswith(prefix):
            raise ValueError(f"Invalid component ID: {cid}")

        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", cid):
            raise ValueError(f"Invalid component ID: {cid}")

        if cid.upper() in self.used_ids:
            raise ValueError(f"Duplicate ID: {cid}")

        self.used_ids.add(cid.upper())

        def p(name):
            return self.node(pins[name])

        def model():
            name = component["spice_model"]

            if not isinstance(name, str):
                raise ValueError(
                    f"{cid}: Invalid SPICE model"
                )

            if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
                raise ValueError(
                    f"{cid}: Invalid model name"
                )

            return name

        # Passive components

        if kind == "resistor":
            value = self.positive(
                params["resistance_ohm"]
            )
            return f"{cid} {p('1')} {p('2')} {value}"

        if kind == "capacitor":
            value = self.positive(
                params["capacitance_f"]
            )

            a, b = (
                ("+", "-") if "+" in pins
                else ("1", "2")
            )

            return f"{cid} {p(a)} {p(b)} {value}"

        if kind == "inductor":
            value = self.positive(
                params["inductance_h"]
            )
            return f"{cid} {p('1')} {p('2')} {value}"

        # Sources

        if kind == "voltage_source":
            value = self.number(
                params["voltage_v"]
            )
            return (
                f"{cid} {p('positive')} "
                f"{p('negative')} DC {value}"
            )

        if kind == "current_source":
            value = self.number(
                params["current_a"]
            )
            return (
                f"{cid} {p('positive')} "
                f"{p('negative')} DC {value}"
            )

        # Semiconductor components

        if kind == "diode":
            return (
                f"{cid} {p('A')} {p('K')} {model()}"
            )

        if kind in {"npn", "pnp"}:
            return (
                f"{cid} {p('C')} {p('B')} "
                f"{p('E')} {model()}"
            )

        if kind in {"nmos", "pmos"}:

            bulk = p("B") if "B" in pins else p("S")

            return (
                f"{cid} {p('D')} {p('G')} "
                f"{p('S')} {bulk} {model()}"
            )

    def generate(self, output):

        self.lines = []
        self.used_ids.clear()

        self.lines.append(
            "PROJECT VOLT - " + self.circuit["circuit_id"]
        )

        for component in self.circuit["components"]:

            line = self.component_line(component)

            self.lines.append(line)

            print("[GENERATED]", line)

        self.lines.extend([
            "",
            ".op",
            ".end"
        ])

        output = Path(output)

        output.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        output.write_text(
            "\n".join(self.lines) + "\n",
            encoding="utf-8"
        )

        print("[NETLIST CREATED]", output)


if __name__ == "__main__":

    if len(sys.argv) != 3:
        raise SystemExit(
            "Usage: netlist_generator.py INPUT OUTPUT"
        )

    circuit = json.loads(
        Path(sys.argv[1]).read_text(
            encoding="utf-8"
        )
    )

    NetlistGenerator(circuit).generate(sys.argv[2])
