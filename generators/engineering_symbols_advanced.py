from engineering_canvas import EngineeringCanvas
import xml.etree.ElementTree as ET


def arrow(c, g, points):
    return ET.SubElement(g, "polygon", {
        "points": points,
        "fill": "#111111",
        "stroke": "none"
    })


def bjt(c, cid, x, y, rotation=0, pnp=False):
    g = c.group(cid, x, y, rotation)

    c.circle(0, 0, 32, parent=g)

    c.line(-60, 0, -14, 0, g)
    c.line(-14, -23, -14, 23, g)

    c.path("M -14 -12 L 20 -32 V -60", g)
    c.path("M -14 12 L 20 32 V 60", g)

    if pnp:
        arrow(c, g, "-14,12 -1,14 -7,25")
    else:
        arrow(c, g, "17,30 4,27 10,17")

    return g


def mosfet(c, cid, x, y, rotation=0, pmos=False):
    g = c.group(cid, x, y, rotation)

    c.path("M -60 0 H -25 M -25 -28 V 28", g)

    c.line(-16, -28, -16, -12, g)
    c.line(-16, -8, -16, 8, g)
    c.line(-16, 12, -16, 28, g)

    c.path("M -16 -20 H 25 V -60", g)
    c.path("M -16 20 H 25 V 60", g)
    c.path("M -16 0 H 25 V 20", g)

    if pmos:
        arrow(c, g, "12,0 0,-6 0,6")
    else:
        arrow(c, g, "-14,0 -2,-6 -2,6")

    return g


def opamp(c, cid, x, y, rotation=0):
    g = c.group(cid, x, y, rotation)

    c.path("M -35 -45 V 45 L 40 0 Z", g)

    c.line(-65, -22, -35, -22, g)
    c.line(-65, 22, -35, 22, g)
    c.line(40, 0, 65, 0, g)

    c.line(-5, -27, -5, -60, g)
    c.line(-5, 27, -5, 60, g)

    c.text(-24, -17, "+", 16, parent=g)
    c.text(-24, 27, "-", 16, parent=g)

    return g


def potentiometer(c, cid, x, y, rotation=0):
    g = c.group(cid, x, y, rotation)

    c.path(
        "M -50 0 H -30 "
        "L -25 -8 L -15 8 "
        "L -5 -8 L 5 8 "
        "L 15 -8 L 25 8 "
        "L 30 0 H 50", g
    )

    c.line(0, -50, 0, -14, g)
    arrow(c, g, "0,-7 -5,-17 5,-17")

    return g


def timer555(c, cid, x, y, rotation=0):
    g = c.group(cid, x, y, rotation)

    c.rect(-60, -70, 120, 140, g)

    pins = [
        ("7", "DIS", -60, -40, -90, -40),
        ("6", "THR", -60, 0, -90, 0),
        ("2", "TRIG", -60, 40, -90, 40),
        ("3", "OUT", 60, 0, 90, 0),
        ("4", "RST", -30, -70, -30, -100),
        ("8", "VCC", 30, -70, 30, -100),
        ("1", "GND", -30, 70, -30, 100),
        ("5", "CTRL", 30, 70, 30, 100)
    ]

    for num, name, ax, ay, bx, by in pins:
        c.line(ax, ay, bx, by, g)

        if ax == -60:
            tx, ty = ax + 10, ay - 5
        elif ax == 60:
            tx, ty = ax - 10, ay - 5
        elif ay < 0:
            tx, ty = ax, ay + 16
        else:
            tx, ty = ax, ay - 7

        c.text(tx, ty, num, 12, parent=g)

    c.text(0, -5, "NE555", 22, parent=g)

    return g


if __name__ == "__main__":
    print("Advanced Engineering Symbols Ready")
