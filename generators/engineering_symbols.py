from engineering_canvas import EngineeringCanvas


def resistor(c, cid, x, y, rotation=0):
    g = c.group(cid, x, y, rotation)
    c.path(
        "M -50 0 H -30 "
        "L -25 -8 L -15 8 "
        "L -5 -8 L 5 8 "
        "L 15 -8 L 25 8 "
        "L 30 0 H 50",
        g
    )
    return g


def capacitor(c, cid, x, y,
              rotation=0, polarized=False):

    g = c.group(cid, x, y, rotation)

    c.line(-50, 0, -6, 0, g)
    c.line(-6, -19, -6, 19, g)

    if polarized:
        c.path("M 10 -19 Q -2 0 10 19", g)
        c.text(-16, -24, "+", 14, parent=g)
        c.line(4, 0, 50, 0, g)
    else:
        c.line(6, -19, 6, 19, g)
        c.line(6, 0, 50, 0, g)

    return g


def inductor(c, cid, x, y, rotation=0):
    g = c.group(cid, x, y, rotation)

    c.path(
        "M -50 0 H -28 "
        "Q -21 -24 -14 0 "
        "Q -7 -24 0 0 "
        "Q 7 -24 14 0 "
        "Q 21 -24 28 0 H 50",
        g
    )

    return g


def diode(c, cid, x, y,
          rotation=0, schottky=False):

    g = c.group(cid, x, y, rotation)

    c.line(-50, 0, -14, 0, g)
    c.path("M -14 -15 L 14 0 L -14 15 Z", g)
    c.line(14, -15, 14, 15, g)
    c.line(14, 0, 50, 0, g)

    if schottky:
        c.path(
            "M 14 -15 H 7 V -10 "
            "M 14 15 H 21 V 10",
            g
        )

    return g


def ground(c, cid, x, y):
    g = c.group(cid, x, y)

    c.line(0, 0, 0, 12, g)
    c.line(-14, 12, 14, 12, g)
    c.line(-9, 18, 9, 18, g)
    c.line(-4, 24, 4, 24, g)

    return g


def dc_source(c, cid, x, y, rotation=0):
    g = c.group(cid, x, y, rotation)

    c.circle(0, 0, 25, parent=g)

    c.line(-50, 0, -25, 0, g)
    c.line(25, 0, 50, 0, g)

    c.line(-18, 0, -8, 0, g)
    c.line(-13, -5, -13, 5, g)
    c.line(8, 0, 18, 0, g)

    return g


if __name__ == "__main__":
    print("Engineering Symbols Ready")
