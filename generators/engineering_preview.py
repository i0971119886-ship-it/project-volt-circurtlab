from engineering_canvas import EngineeringCanvas
from engineering_symbols import *

c = EngineeringCanvas(900, 600)

c.text(450, 35, "PROJECT VOLT - ENGINEERING SYMBOL LIBRARY", 22)

resistor(c, "R1", 150, 130)
c.text(150, 175, "Resistor")

capacitor(c, "C1", 450, 130)
c.text(450, 175, "Capacitor")

capacitor(c, "C2", 750, 130, polarized=True)
c.text(750, 175, "Polarized Capacitor")

inductor(c, "L1", 150, 300)
c.text(150, 345, "Inductor")

diode(c, "D1", 450, 300)
c.text(450, 345, "Diode")

diode(c, "D2", 750, 300, schottky=True)
c.text(750, 345, "Schottky Diode")

dc_source(c, "V1", 150, 470)
c.text(150, 515, "DC Source")

ground(c, "GND1", 450, 450)
c.text(450, 515, "Ground")

c.save("schematic/engineering/symbols_v1.svg")
