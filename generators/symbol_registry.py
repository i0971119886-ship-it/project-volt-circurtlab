import math

import engineering_symbols as basic
import engineering_symbols_advanced as advanced
import engineering_symbols_digital as digital


class SymbolRegistry:

    def __init__(self):
        self.symbols = {}
        self.register_defaults()

    def register(self, name, renderer, pins):
        self.symbols[name.upper()] = {
            "renderer": renderer,
            "pins": pins
        }

    def register_defaults(self):

        p2 = {
            "1": [-50, 0],
            "2": [50, 0]
        }

        diode_pins = {
            "A": [-50, 0],
            "K": [50, 0]
        }

        self.register(
            "RESISTOR", basic.resistor, p2
        )

        self.register(
            "CAPACITOR", basic.capacitor, p2
        )

        self.register(
            "CAPACITOR_POLARIZED",
            lambda c, cid, x, y, r:
                basic.capacitor(
                    c, cid, x, y, r,
                    polarized=True
                ),
            {"+": [-50, 0], "-": [50, 0]}
        )

        self.register(
            "INDUCTOR", basic.inductor, p2
        )

        self.register(
            "DIODE", basic.diode, diode_pins
        )

        self.register(
            "SCHOTTKY_DIODE",
            lambda c, cid, x, y, r:
                basic.diode(
                    c, cid, x, y, r,
                    schottky=True
                ),
            diode_pins
        )

        self.register(
            "DC_SOURCE", basic.dc_source,
            {
                "positive": [-50, 0],
                "negative": [50, 0]
            }
        )

        self.register(
            "GROUND",
            lambda c, cid, x, y, r:
                basic.ground(c, cid, x, y),
            {"1": [0, 0]}
        )

        bjt_pins = {
            "B": [-60, 0],
            "C": [20, -60],
            "E": [20, 60]
        }

        self.register(
            "NPN",
            lambda c, cid, x, y, r:
                advanced.bjt(
                    c, cid, x, y, r,
                    pnp=False
                ),
            bjt_pins
        )

        self.register(
            "PNP",
            lambda c, cid, x, y, r:
                advanced.bjt(
                    c, cid, x, y, r,
                    pnp=True
                ),
            bjt_pins
        )

        mosfet_pins = {
            "G": [-60, 0],
            "D": [25, -60],
            "S": [25, 60]
        }

        self.register(
            "NMOS",
            lambda c, cid, x, y, r:
                advanced.mosfet(
                    c, cid, x, y, r,
                    pmos=False
                ),
            mosfet_pins
        )

        self.register(
            "PMOS",
            lambda c, cid, x, y, r:
                advanced.mosfet(
                    c, cid, x, y, r,
                    pmos=True
                ),
            mosfet_pins
        )

        self.register(
            "OPAMP", advanced.opamp,
            {
                "+": [-65, -22],
                "-": [-65, 22],
                "OUT": [65, 0],
                "V+": [-5, -60],
                "V-": [-5, 60]
            }
        )

        self.register(
            "POTENTIOMETER",
            advanced.potentiometer,
            {
                "1": [-50, 0],
                "2": [0, -50],
                "3": [50, 0]
            }
        )

        self.register(
            "NE555", advanced.timer555,
            {
                "1": [-30, 100],
                "2": [-90, 40],
                "3": [90, 0],
                "4": [-30, -100],
                "5": [30, 100],
                "6": [-90, 0],
                "7": [-90, -40],
                "8": [30, -100]
            }
        )

        for kind in [
            "AND", "OR", "NOT", "NAND",
            "NOR", "XOR", "XNOR", "BUFFER"
        ]:

            if kind in {"NOT", "BUFFER"}:
                pins = {
                    "A": [-80, 0],
                    "Y": [80, 0]
                }
            else:
                pins = {
                    "A": [-80, -18],
                    "B": [-80, 18],
                    "Y": [80, 0]
                }

            self.register(
                kind,
                lambda c, cid, x, y, r, k=kind:
                    digital.logic_gate(
                        c, cid, x, y, k, r
                    ),
                pins
            )

        for count in [
            4, 6, 8, 14, 16, 18, 20,
            24, 28, 32, 40, 48, 64
        ]:

            self.register(
                f"IC_{count}PIN",
                lambda c, cid, x, y, r, n=count:
                    digital.integrated_circuit(
                        c, cid, x, y,
                        pin_count=n,
                        label=f"IC-{n}",
                        rotation=r
                    ),
                self.ic_pins(count)
            )

        for model, definition in digital.IC_MODELS.items():

            count = definition[0]

            self.register(
                model,
                lambda c, cid, x, y, r, m=model:
                    digital.specific_ic(
                        c, cid, x, y, m, r
                    ),
                self.ic_pins(count)
            )

        for kind in ["D", "JK", "SR", "T"]:

            pins = {
                "Q": [90, -30],
                "QBAR": [90, 30],
                "CLK": [-90, 35]
            }

            if kind in {"D", "T"}:
                pins[kind] = [-90, -30]

            elif kind == "JK":
                pins["J"] = [-90, -30]
                pins["K"] = [-90, 0]

            else:
                pins["S"] = [-90, -30]
                pins["R"] = [-90, 0]

            self.register(
                kind + "_FLIPFLOP",
                lambda c, cid, x, y, r, k=kind:
                    digital.flipflop(
                        c, cid, x, y, k, r
                    ),
                pins
            )

    @staticmethod
    def ic_pins(count):

        rows = count // 2
        pins = {}

        for i in range(rows):
            y = (i - (rows - 1) / 2) * 24

            pins[str(i + 1)] = [-115, y]
            pins[str(count - i)] = [115, y]

        return pins

    def draw(self, canvas, symbol_id, component_id,
             x, y, rotation=0):

        name = symbol_id.upper()

        group = self.symbols[name]["renderer"](
            canvas, component_id, x, y, rotation
        )

        group.set("data-symbol-id", name)

        return group

    def pin_position(
        self, symbol_id, pin_id,
        x, y, rotation=0
    ):

        symbol = self.symbols[symbol_id.upper()]

        if symbol_id.upper() == "GROUND":
            rotation = 0

        px, py = symbol["pins"][str(pin_id)]

        a = math.radians(rotation)

        return (
            round(x + px * math.cos(a)
                    - py * math.sin(a), 6),

            round(y + px * math.sin(a)
                    + py * math.cos(a), 6)
        )

    def list_symbols(self):
        return sorted(self.symbols)


if __name__ == "__main__":

    registry = SymbolRegistry()

    for name in registry.list_symbols():
        print("[REGISTERED]", name)

    assert registry.pin_position(
        "RESISTOR", "1", 100, 100, 90
    ) == (100.0, 50.0)

    print("-" * 50)
    print("TOTAL SYMBOLS:", len(registry.symbols))
    print("[PASS] Pin rotation")
    print("SYMBOL REGISTRY READY")
