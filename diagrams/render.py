"""Write compact homepage and offline guide illustrations without repeated artwork."""

from pathlib import Path
import runpy
import sys
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SVG = "{http://www.w3.org/2000/svg}"


def render(destination):
    compose = runpy.run_path(ROOT / ".agents/skills/bmforge-graphics/scripts/compose.py")["compose"]
    for name in ("project-skills.en.svg", "project-skills.uk.svg", "workflows.svg", "traces.svg"):
        source = ROOT / "diagrams" / name
        drawing = ET.fromstring(compose(source, "BMForge", ROOT / "pages/images/bmforge.png"))
        for node in list(drawing):
            if node.tag == SVG + "image" or node.get("id") == "header":
                drawing.remove(node)
        # Keep the dark canvas for white connectors when opened outside the site.
        # Crop to the architecture, including its outlines and arrowheads.
        if name.startswith("project-skills."):
            drawing.set("viewBox", "0 60 1536 896")
        else:
            drawing.set("viewBox", "0 168 1536 680")
        del drawing.attrib["width"], drawing.attrib["height"]
        with (destination / name).open("xb") as output:
            ET.ElementTree(drawing).write(output, encoding="utf-8")
            output.write(b"\n")


if __name__ == "__main__":
    render(Path(sys.argv[1]))
