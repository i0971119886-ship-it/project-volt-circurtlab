from pathlib import Path
import xml.etree.ElementTree as ET


class EngineeringCanvas:
    def __init__(self, width=1200, height=800):
        self.width = width
        self.height = height

        self.root = ET.Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": str(width),
            "height": str(height),
            "viewBox": f"0 0 {width} {height}"
        })

        ET.SubElement(self.root, "rect", {
            "width": str(width),
            "height": str(height),
            "fill": "white"
        })

    def group(self, component_id, x=0, y=0, rotation=0):
        return ET.SubElement(self.root, "g", {
            "id": component_id,
            "data-component-id": component_id,
            "transform": (
                f"translate({x},{y}) "
                f"rotate({rotation})"
            ),
            "stroke": "#111111",
            "stroke-width": "1.6",
            "fill": "none",
            "stroke-linecap": "round",
            "stroke-linejoin": "round"
        })

    def line(self, x1, y1, x2, y2, parent=None):
        parent = self.root if parent is None else parent

        return ET.SubElement(parent, "line", {
            "x1": str(x1),
            "y1": str(y1),
            "x2": str(x2),
            "y2": str(y2),
            "stroke": "#111111",
            "stroke-width": "1.6"
        })

    def path(self, d, parent=None):
        parent = self.root if parent is None else parent

        return ET.SubElement(parent, "path", {
            "d": d,
            "stroke": "#111111",
            "stroke-width": "1.6",
            "fill": "none"
        })

    def circle(self, x, y, r, fill="none", parent=None):
        parent = self.root if parent is None else parent

        return ET.SubElement(parent, "circle", {
            "cx": str(x),
            "cy": str(y),
            "r": str(r),
            "fill": fill,
            "stroke": "#111111",
            "stroke-width": "1.4"
        })

    def rect(self, x, y, w, h, parent=None):
        parent = self.root if parent is None else parent

        return ET.SubElement(parent, "rect", {
            "x": str(x),
            "y": str(y),
            "width": str(w),
            "height": str(h),
            "fill": "white",
            "stroke": "#111111",
            "stroke-width": "1.6"
        })

    def text(self, x, y, value, size=14,
             anchor="middle", parent=None):

        parent = self.root if parent is None else parent

        element = ET.SubElement(parent, "text", {
            "x": str(x),
            "y": str(y),
            "font-family": "Times New Roman, serif",
            "font-size": str(size),
            "text-anchor": anchor,
            "fill": "#111111",
            "stroke": "none"
        })

        element.text = str(value)
        return element

    def wire(self, points):
        d = f"M {points[0][0]} {points[0][1]}"

        for x, y in points[1:]:
            d += f" L {x} {y}"

        return self.path(d)

    def junction(self, x, y):
        return self.circle(x, y, 2.8, "#111111")

    def save(self, filename):
        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        ET.ElementTree(self.root).write(
            path,
            encoding="utf-8",
            xml_declaration=True
        )

        print("[SVG GENERATED]", path)


if __name__ == "__main__":
    print("Engineering Canvas Ready")
