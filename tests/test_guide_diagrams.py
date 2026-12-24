"""Check the editable diagrams shipped in guides and project scenarios."""

import json
import re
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
            'docs/up/UP-01.md': ['sequence'] * 2,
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
                                     ['verify', 'provision', 'deprovision', 'decommission'])
                if name == 'docs/up/UP-01.md':
                    loop, = views[1]['fragments']
                    self.assertEqual(loop['operator'], 'loop')
                    self.assertEqual(loop['operands'], [
                        {'guard': 'for each required observation', 'messageIds': ['m6', 'm7']}])
                for view in views:
                    self.check_view(view)
