from engineering_canvas import EngineeringCanvas
from engineering_symbols_advanced import *

c = EngineeringCanvas(1200, 900)

c.text(600, 40, "PROJECT VOLT - ADVANCED SYMBOLS", 24)

bjt(c, "Q1", 200, 170)
c.text(200, 255, "NPN BJT")

bjt(c, "Q2", 600, 170, pnp=True)
c.text(600, 255, "PNP BJT")

mosfet(c, "Q3", 1000, 170)
c.text(1000, 255, "NMOS")

mosfet(c, "Q4", 200, 430, pmos=True)
c.text(200, 515, "PMOS")

opamp(c, "U1", 600, 430)
c.text(600, 515, "Operational Amplifier")

potentiometer(c, "RV1", 1000, 430)
c.text(1000, 515, "Potentiometer")

timer555(c, "U2", 200, 720)
c.text(200, 855, "NE555 Timer")

c.save("schematic/engineering/symbols_v2.svg")
