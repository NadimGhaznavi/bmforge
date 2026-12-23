"""Opt-in real Qt WebEngine and BMUml guide checks, including keyboard navigation."""

import json
import os
import re
import unittest


@unittest.skipUnless(os.environ.get('BMFORGE_GUI_TEST') == '1', 'Set BMFORGE_GUI_TEST=1 in a desktop session')
class GuideDiagramTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def evaluate(self, script):
        from PySide6.QtCore import QEventLoop, QTimer

        values = []
        loop = QEventLoop()
        self.web.page().runJavaScript(script, 0, lambda value: (values.append(value), loop.quit()))
        QTimer.singleShot(2000, loop.quit)
        loop.exec()
        self.assertTrue(values, 'JavaScript did not answer')
        return values[0]

    def test_bmuml_documentation_diagrams_render_offline(self):
        from skill_source import ROOT, manager
        import bmuml
        from PySide6.QtCore import QEventLoop, QTimer, QUrl
        from PySide6.QtWebEngineWidgets import QWebEngineView

        self.web = QWebEngineView()
        self.addCleanup(self.web.close)
        scripts = "".join(f'<script src="{path.as_uri()}"></script>' for path in bmuml.SCRIPTS)
        html = f'<link rel="stylesheet" href="{bmuml.STYLESHEET.as_uri()}">{scripts}<body></body>'
        loop = QEventLoop()
        self.web.loadFinished.connect(loop.quit)
        QTimer.singleShot(10000, loop.quit)
        self.web.setHtml(html, QUrl.fromLocalFile(str(bmuml.ASSET_DIR) + "/"))
        self.web.show()
        loop.exec()
        self.assertTrue(self.evaluate("typeof bmuml.render === 'function'"))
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
                content = ((ROOT / name).read_text() if name.startswith(('docs/', 'pages/'))
                           else package[name].decode())
                blocks = re.findall(r"^```json bmuml\n(.*?)\n```$", content, re.M | re.S)
                views = [json.loads(block) for block in blocks]
                self.assertEqual([view['type'] for view in views], expected)
                self.assertNotIn('```mermaid', content)
                if name == 'docs/up/UP-01.md':
                    loop, = views[1]['fragments']
                    self.assertEqual(loop['operator'], 'loop')
                    self.assertEqual(loop['operands'], [
                        {'guard': 'for each required observation', 'messageIds': ['m6', 'm7']}])
                for view in views:
                    result = self.evaluate("""(view => {
                        const host = document.createElement('div');
                        host.style.height = '800px';
                        document.body.replaceChildren(host);
                        document.body.style.display = 'block';
                        try {
                            const diagram = bmuml.render(host, view);
                            const list = host.querySelector('[role=listbox]');
                            const selected = [];
                            if (view.fragments) {
                                for (const option of list.querySelectorAll('[role=option]')) {
                                    list.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter'}));
                                    selected.push(list.querySelector('[aria-selected=true]').textContent);
                                    list.dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowDown'}));
                                }
                            }
                            const title = list.getAttribute('aria-label');
                            diagram.destroy();
                            return JSON.stringify([title, selected]);
                        } catch (error) {
                            return JSON.stringify(error.message);
                        }
                    })(""" + json.dumps(view) + ")")
                    result = json.loads(result)
                    self.assertIsInstance(result, list, result)
                    title, selected = result
                    self.assertEqual(title, view['title'])
                    if 'fragments' in view:
                        guards = {mid: f"{frame['operator']} [{operand['guard']}]"
                                  for frame in view['fragments'] for operand in frame['operands']
                                  for mid in operand['messageIds']}
                        messages = selected[len(view['lifelines']):]
                        self.assertEqual(len(messages), len(view['messages']))
                        for item, label in zip(view['messages'], messages):
                            self.assertIn(item['label'], label)
                            if item['id'] in guards:
                                self.assertIn(guards[item['id']], label)
                            else:
                                self.assertNotIn('[', label)


if __name__ == '__main__':
    unittest.main()
