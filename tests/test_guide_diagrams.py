"""Check the editable diagrams shipped in guides and project scenarios."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from skill_source import ROOT, manager


class GuideDiagramTests(unittest.TestCase):
    def check_view(self, view):
        self.assertTrue(view["title"].strip())
        sequence = view["type"] == "sequence"
        nodes = view["lifelines" if sequence else "nodes"]
        edges = view["messages" if sequence else "flows"]
        ids = [item["id"] for item in nodes + edges]
        self.assertTrue(all(key.strip() for key in ids))
        self.assertEqual(len(ids), len(set(ids)))
        participants = {node["id"] for node in nodes}
        self.assertTrue(edges)
        for edge in edges:
            self.assertIn(edge["from" if sequence else "source"], participants)
            self.assertIn(edge["to" if sequence else "target"], participants)
            if sequence:
                self.assertTrue(edge["label"].strip())

        order = [edge["id"] for edge in edges]
        for fragment in view.get("fragments", []):
            self.assertTrue(sequence)
            self.assertIn(fragment["operator"], ("alt", "loop"))
            operands = fragment["operands"]
            if fragment["operator"] == "loop":
                self.assertEqual(len(operands), 1)
            else:
                self.assertGreaterEqual(len(operands), 2)
            previous = -1
            for operand in operands:
                guard = operand["guard"].strip()
                self.assertTrue(guard)
                self.assertFalse(guard.startswith("[") or guard.endswith("]"))
                messages = operand["messageIds"]
                self.assertTrue(messages)
                self.assertIn(messages[0], order)
                start = order.index(messages[0])
                self.assertGreater(start, previous)
                self.assertEqual(messages, order[start:start + len(messages)])
                previous = start + len(messages) - 1

    def test_guide_diagram_definitions(self):
        package = manager.bundle(ROOT, 'bmforge-up-docs')
        examples = {
            'references/usdp/design.md': ['sequence'],
            'references/usdp/testing.md': ['activity'],
            'references/example.md': ['sequence'],
            'assets/scenario.md': ['sequence'],
            'docs/up/SK-01.md': ['sequence'] * 2,
            'docs/up/SK-02.md': ['sequence'] * 2,
            'docs/up/SK-05.md': ['sequence'],
            'docs/up/UP-01.md': ['sequence'] * 3,
            'docs/up/testing.md': ['sequence'] * 3,
        }
        for name, expected in examples.items():
            with self.subTest(document=name):
                content = ((ROOT / name).read_text() if name.startswith('docs/')
                           else package[name].decode())
                blocks = re.findall(r"^```json bmuml\n(.*?)\n```$", content, re.M | re.S)
                views = [json.loads(block) for block in blocks]
                self.assertEqual([view['type'] for view in views], expected)
                self.assertNotIn('```mermaid', content)
                if name == 'docs/up/SK-01.md':
                    alternative, = views[0]['fragments']
                    self.assertEqual(alternative['operator'], 'alt')
                    self.assertEqual([item['guard'] for item in alternative['operands']],
                                     ['delivery missing', 'delivery verified'])
                if name == 'docs/up/UP-01.md':
                    loop, = views[1]['fragments']
                    self.assertEqual(loop['operator'], 'loop')
                    self.assertEqual(loop['operands'], [
                        {'guard': 'for each required observation', 'messageIds': ['m6', 'm7']}])
                for view in views:
                    self.check_view(view)

    def test_project_model_build(self):
        site_page = (ROOT / "pages/project-model.md").read_text()
        self.assertIn("layout: single", site_page)
        self.assertIn("data-bmuml-browser", site_page)
        assets = re.findall(r"{{ '/pages/model/([^']+)' \| relative_url }}", site_page)
        self.assertEqual(assets, ["bmuml.css", "browser.css", "cytoscape-3.34.3.min.js",
                                  "bmuml.js", "model.js", "browser.js"])
        self.assertEqual(site_page.count("<script defer "), 4)
        workflow = (ROOT / ".github/workflows/jekyll-gh-pages.yml").read_text()
        steps = ["if: github.ref == 'refs/heads/main'", "skills/bmforge-up-docs/assets/requirements-model.txt",
                 'scripts/build-model --site --repository "$GITHUB_REPOSITORY"',
                 '--revision "$GITHUB_SHA" --output pages/model', "actions/jekyll-build-pages",
                 "test ! -e _site/docs", "diff -r pages/model _site/pages/model",
                 "actions/upload-pages-artifact"]
        positions = [workflow.index(step) for step in steps]
        self.assertEqual(positions, sorted(positions))

        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        docs = root / "docs/up"
        docs.mkdir(parents=True)
        expected = []
        for name in ("SK-02", "SK-01", "SK-05", "UP-01", "testing"):
            path = f"docs/up/{name}.md"
            text = (ROOT / path).read_text()
            (root / path).write_text(text + "\nUnpublished prose\n")
            for match in re.finditer(r"^```json bmuml\n(.*?)\n```$", text, re.M | re.S):
                first = text.count("\n", 0, match.start()) + 1
                last = text.count("\n", 0, match.end()) + 1
                expected.append((path, first, last, json.loads(match[1])))
        (docs / "private.md").write_text((docs / "SK-02.md").read_text())
        self.assertEqual(len(expected), 11)
        for _, _, _, view in expected[:2]:
            manager_id, = [line["modelId"] for line in view["lifelines"] if line["id"] == "manager"]
            self.assertEqual(manager_id, "start_check_entry")

        commands = [line["modelId"] for _, _, _, view in expected
                    for line in view["lifelines"] if line["id"] == "command"]
        self.assertEqual(commands, ["scripts/test"] * 5)

        revision = "abcdef01" * 5

        def build(output, *options):
            env = dict(os.environ, PATH=f"{Path(sys.executable).parent}:{os.environ['PATH']}")
            return subprocess.run([ROOT / "scripts/build-model", "--revision", revision,
                                   "--output", output, *options], cwd=root, env=env,
                                  capture_output=True, text=True, timeout=20)

        site = ("--site", "--repository", "NadimGhaznavi/bmforge")
        for mode, options in (("local", ()), ("site", site)):
            output = root / mode
            result = build(output, *options)
            self.assertEqual(result.returncode, 0, result.stderr)
            files = set(assets) | {"bmuml-LICENSE.txt", "cytoscape-LICENSE"}
            if mode == "local":
                files.add("index.html")
            self.assertEqual({p.name for p in output.iterdir()}, files)
            payload = (output / "model.js").read_text()
            self.assertNotIn("Unpublished prose", payload)
            model = json.loads(payload.strip().removeprefix("window.bmumlModel=").removesuffix(";"))
            self.assertEqual((model["project"], model["revision"]), ("BMForge", revision))
            for entry, (path, first, last, view) in zip(model["entries"], expected, strict=True):
                self.assertEqual((entry["path"], entry["line"], entry["end"]), (path, first, last))
                self.assertEqual(entry["view"], view)
                if mode == "local":
                    self.assertEqual((output / entry["url"]).resolve(strict=True), root / path)
                else:
                    self.assertEqual(entry["url"], "https://github.com/NadimGhaznavi/bmforge/blob/"
                                     f"{revision}/{path}?plain=1#L{first}-L{last}")

        good = (root / "site/model.js").read_text()
        (docs / "SK-02.md").write_text("```json bmuml\n{\n```\n")
        failed = build(root / "rejected", *site)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("docs/up/SK-02.md", failed.stderr)
        self.assertFalse((root / "rejected/model.js").exists())
        self.assertEqual((root / "site/model.js").read_text(), good)
