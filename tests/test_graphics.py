"""Static graphics contract and authoring helper. No renderer or network required."""

import base64
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/bmforge-graphics"
BRAND = SKILL / "assets/bear-and-moose"
SVG = "{http://www.w3.org/2000/svg}"
HREF = "{http://www.w3.org/1999/xlink}href"


def luminance(colour):
    channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
    return sum(c * w for c, w in zip(linear, (.2126, .7152, .0722)))


def image_bytes(root, name):
    href = root.find(f".//*[@id='{name}']").get(HREF)
    return base64.b64decode(href.removeprefix("data:image/png;base64,"), validate=True)


class GraphicsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.logo = self.folder / "logo.png"
        sample = ET.parse(ROOT / "pages/images/graphics-architecture.svg").getroot()
        self.logo.write_bytes(image_bytes(sample, "logo"))

    def render(self, source, output, project="BMForge"):
        return subprocess.run([sys.executable, SKILL / "scripts/compose.py", source,
                               "--logo", self.logo, "--project", project, "--output", output],
                              cwd=self.folder, capture_output=True, text=True)

    def test_graphics_contract_and_identity(self):
        page = (ROOT / "pages/component-graphics.md").read_text()
        for entry in ('component_id: "bmforge.graphics"', 'spec_version: "0.1.0"',
                      'spec_status: "draft"', "## Approved runtime modules", "## Acceptance checks"):
            self.assertIn(entry, page)
        palette = json.loads((BRAND / "palette.json").read_text())
        frame = (BRAND / "header.svg").read_text()
        for value in palette.values():
            self.assertIn(value, frame)
        for surface in ("midnight", "charcoal"):
            for colour, minimum in (("snow", 4.5), ("silver", 4.5), ("amber", 4.5),
                                    ("orange", 3), ("granite", 3)):
                ratio = (luminance(palette[colour]) + .05) / (luminance(palette[surface]) + .05)
                self.assertGreaterEqual(ratio, minimum, (colour, surface))

    def test_all_templates_are_portable_and_reproduce_published_examples(self):
        for view in ("architecture", "data-flow", "activity", "sequence"):
            with self.subTest(view=view):
                source = BRAND / f"templates/{view}.svg"
                output = self.folder / source.name
                result = self.render(source, output)
                self.assertEqual(result.returncode, 0, result.stderr)
                root = ET.parse(output).getroot()
                self.assertEqual(root.get("viewBox"), "0 0 1536 1024")
                self.assertEqual(root.get("role"), "img")
                self.assertEqual(root.get("aria-labelledby"), "title desc")
                self.assertTrue(root.findtext(SVG + "title").startswith("BMForge"))
                self.assertTrue(root.findtext(SVG + "desc"))
                self.assertIn('"id":"bmforge.graphics","spec_version":"0.1.0"', root.findtext(SVG + "metadata"))
                ids = [e.get("id") for e in root.iter() if e.get("id")]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertEqual(image_bytes(root, "landscape"), (BRAND / "background.png").read_bytes())
                self.assertEqual(image_bytes(root, "logo"), self.logo.read_bytes())
                for element in root.iter():
                    if HREF in element.attrib and element.tag != SVG + "image":
                        self.assertIn(element.get(HREF), {"#" + name for name in ids})
                for target in re.findall(r"url\(#([^)]+)\)", output.read_text()):
                    self.assertIn(target, ids)
                if view in ("architecture", "data-flow"):
                    published = ROOT / f"pages/images/graphics-{view}.svg"
                    self.assertEqual(output.read_bytes(), published.read_bytes())

    def test_localized_edit_keeps_artwork_and_protects_existing_output(self):
        source = self.folder / "view.svg"
        template = (BRAND / "templates/activity.svg").read_text()
        source.write_text(template.replace('xml:lang="en"', 'xml:lang="uk"')
                          .replace("Envelope validation", "Перевірка повідомлення"))
        out = self.folder / "uk.svg"
        result = self.render(source, out, "A & B")
        self.assertEqual(result.returncode, 0, result.stderr)
        root = ET.parse(out).getroot()
        self.assertEqual(root.get("{http://www.w3.org/XML/1998/namespace}lang"), "uk")
        self.assertEqual(root.findtext(SVG + "title"), "A & B — Перевірка повідомлення")
        self.assertEqual(image_bytes(root, "landscape"), (BRAND / "background.png").read_bytes())
        original = out.read_bytes()
        self.assertNotEqual(self.render(source, out).returncode, 0)
        self.assertEqual(out.read_bytes(), original)

    def test_rejects_bad_foreground_or_logo_before_writing(self):
        template = (BRAND / "templates/architecture.svg").read_text()
        source, out = self.folder / "input.svg", self.folder / "output.svg"
        for old, new in (("#agent", "https://example.invalid/icon.svg"), ("#agent", "#missing"),
                         ('id="actors"', 'id="logo"'), ('class="link"', 'class="typo"'),
                         ("Project architecture", ""), ("</svg>", "<script/></svg>"),
                         ("<rect ", '<rect onclick="run()" '), ("1536 1024", "10 10")):
            with self.subTest(change=(old, new)):
                source.write_text(template.replace(old, new))
                self.assertNotEqual(self.render(source, out).returncode, 0)
                self.assertFalse(out.exists())
        source.write_text(template)
        self.logo.write_bytes(b"invalid")
        self.assertNotEqual(self.render(source, out).returncode, 0)
        self.assertFalse(out.exists())
