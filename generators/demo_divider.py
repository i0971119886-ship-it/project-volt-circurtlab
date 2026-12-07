from engineering_canvas import EngineeringCanvas
from symbol_registry import SymbolRegistry

c = EngineeringCanvas(800, 650)
s = SymbolRegistry()

# Component Objects
s.draw(c, "DC_SOURCE", "V1", 140, 300, 90)
s.draw(c, "RESISTOR", "R1", 400, 180, 90)
s.draw(c, "RESISTOR", "R2", 400, 390, 90)
s.draw(c, "GROUND", "GND1", 400, 540)

# Obtain actual pin coordinates
v_positive = s.pin_position(
    "DC_SOURCE", "positive", 140, 300, 90
)

v_negative = s.pin_position(
    "DC_SOURCE", "negative", 140, 300, 90
)

r1_p1 = s.pin_position(
    "RESISTOR", "1", 400, 180, 90
)

r1_p2 = s.pin_position(
    "RESISTOR", "2", 400, 180, 90
)

r2_p1 = s.pin_position(
    "RESISTOR", "1", 400, 390, 90
)

r2_p2 = s.pin_position(
    "RESISTOR", "2", 400, 390, 90
)

# VIN connection
c.wire([
    v_positive,
    (140, 80),
    (400, 80),
    r1_p1
])

# VOUT connection
c.wire([
    r1_p2,
    r2_p1
])

c.wire([
    (400, 285),
    (650, 285)
])

c.junction(400, 285)
c.circle(650, 285, 3)

# Ground connection
c.wire([
    v_negative,
    (140, 540),
    (400, 540),
    r2_p2
])

# Labels
c.text(270, 65, "VIN", 18)
c.text(650, 270, "VOUT", 18)

c.text(90, 290, "V1", 18)
c.text(90, 315, "12 V", 18)

c.text(445, 175, "R1", 18)
c.text(445, 198, "1 kΩ", 18)

c.text(445, 385, "R2", 18)
c.text(445, 408, "2 kΩ", 18)

c.save(
    "schematic/engineering/divider_v1.svg"
)

print("SCHEMATIC COMPLETE")
