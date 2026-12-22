"""Opt-in real Qt WebEngine and BMUml integration, including keyboard navigation."""

from dataclasses import replace
import json
import os
from pathlib import Path
import re
import time
import unittest


@unittest.skipUnless(os.environ.get('BMFORGE_GUI_TEST') == '1', 'Set BMFORGE_GUI_TEST=1 in a desktop session')
class BrowserGuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def open_page(self, view):
        from bmforge.constants.DDesktop import DDesktop
        from bmforge.interface.BrowserWindow import BrowserWindow
        from bmforge.interface.Localizer import Localizer
        from bmforge.interface.UseCasePage import UseCasePage

        localizer = Localizer(DDesktop.LOCALES_DIR)
        self.page = UseCasePage(localizer, 'en')
        self.window = BrowserWindow(self.page.render(view), localizer, 'en')
        self.addCleanup(self.window.close)
        self.window.show()
        self.await_diagram(len(view.use_cases))

    def evaluate(self, script):
        from PySide6.QtCore import QEventLoop, QTimer

        values = []
        loop = QEventLoop()
        self.window.web.page().runJavaScript(script, 0, lambda value: (values.append(value), loop.quit()))
        QTimer.singleShot(2000, loop.quit)
        loop.exec()
        self.assertTrue(values, 'JavaScript did not answer')
        return values[0]

    def await_diagram(self, expected_cases, expected_state=None):
        from PySide6.QtTest import QTest

        expected_state = expected_state or ('ready' if expected_cases else 'empty')
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            state = self.evaluate("document.getElementById('diagram')?.dataset.renderState")
            count = self.evaluate("document.querySelectorAll('.case-button').length")
            if state in ('ready', 'error', 'empty') and count == expected_cases:
                self.assertEqual(state, expected_state, self.evaluate("document.getElementById('diagram-error').textContent"))
                return
            QTest.qWait(100)
        self.fail('The local BMUml diagram did not render')

    def test_local_diagram_and_read_only_use_case_navigation(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        import bmuml
        from test_browser import sample_view

        view = sample_view()
        if os.environ.get('BMFORGE_TEST_CONFIG'):
            from bmforge.interface.Configuration import Configuration
            from bmforge.interface.DbMgr import DbMgr
            from bmforge.interface.UseCaseDb import UseCaseDb
            with DbMgr(**Configuration(os.environ['BMFORGE_TEST_CONFIG']).database) as database:
                view = UseCaseDb(database).load('bmforge')
        self.open_page(view)
        window = self.window
        evaluate = self.evaluate
        self.assertEqual(evaluate("bmuml.version"), bmuml.__version__)
        self.assertTrue(evaluate("Boolean(document.querySelector('#diagram svg'))"))
        options = "Array.from(document.querySelectorAll('#diagram [role=option]'), o => o.textContent)"
        entries = json.loads(evaluate(f"JSON.stringify({options})"))
        self.assertIn('subject BMForge', entries)
        self.assertIn('actor Human', entries)
        self.assertIn('association actor:human ↔ case:UC-001', entries)
        selected = "document.querySelector('#diagram [aria-selected=true]')?.textContent"
        self.assertEqual(evaluate(selected), 'use-case Browse use cases')
        self.assertEqual(evaluate("document.getElementById('case-title').textContent"), 'Browse use cases')
        screenshot = os.environ.get('BMFORGE_GUI_SCREENSHOT')
        if screenshot:
            QTest.qWait(500)
            self.assertTrue(window.grab().save(str(Path(screenshot).resolve())))

        # IDs can coincide across kinds. Two cases can share the same actor.
        second = replace(view.use_cases[0], id='UC-002', title='Inspect "details"',
                         actor_id='UC-001', actor_name='Reviewer', goal='<script>inert data</script>',
                         precondition='A review is open', basic_flow=('Select', 'Compare'),
                         postcondition='The reviewer has read the differences')
        third = replace(second, id='UC-003', title='Check <em>text</em>')
        window.web.setHtml(self.page.render(replace(view, use_cases=(*view.use_cases, second, third))),
                           window.web.url())
        self.await_diagram(expected_cases=3)
        entries = json.loads(evaluate(f"JSON.stringify({options})"))
        self.assertEqual(entries.count('actor Reviewer'), 1)
        self.assertIn('association actor:UC-001 ↔ case:UC-002', entries)
        self.assertIn('association actor:UC-001 ↔ case:UC-003', entries)
        self.assertIn('use-case ' + third.title, entries)
        self.assertFalse(evaluate("Boolean(document.querySelector('#diagram em'))"))
        evaluate("document.querySelectorAll('.case-button')[1].focus()")
        QTest.keyClick(window.web.focusProxy(), Qt.Key.Key_Space)
        QTest.qWait(100)
        self.assertEqual(evaluate(selected), 'use-case ' + second.title)
        for field, expected in (('id', second.id), ('title', second.title), ('actor', second.actor_name),
                                ('goal', second.goal), ('precondition', second.precondition),
                                ('postcondition', second.postcondition)):
            with self.subTest(field=field):
                self.assertEqual(evaluate(f"document.getElementById('case-{field}').textContent"), expected)
        flow = evaluate("JSON.stringify(Array.from(document.querySelectorAll('#case-flow li'), li => li.textContent))")
        self.assertEqual(json.loads(flow), list(second.basic_flow))
        self.assertFalse(evaluate("Boolean(document.querySelector('#case-goal script'))"))
        window.resize(580, 900)
        QTest.qWait(100)
        self.assertFalse(evaluate("document.documentElement.scrollWidth > window.innerWidth"))
        evaluate("document.querySelector('#diagram [role=listbox]').focus()")
        QTest.keyClick(window.web.focusProxy(), Qt.Key.Key_Left)
        QTest.keyClick(window.web.focusProxy(), Qt.Key.Key_Return)
        QTest.qWait(100)
        self.assertEqual(evaluate(selected), 'use-case Browse use cases')
        self.assertEqual(evaluate("document.querySelector('.case-button[aria-pressed=true]').dataset.useCaseId"),
                         'UC-001')
        self.assertEqual(evaluate("document.getElementById('case-goal').textContent"), view.use_cases[0].goal)
        QTest.keyClick(window.web.focusProxy(), Qt.Key.Key_Escape)
        QTest.qWait(100)
        self.assertFalse(evaluate(selected))
        self.assertEqual(evaluate("document.getElementById('case-id').textContent"), 'UC-001')

    def test_empty_model_and_renderer_error_are_distinct(self):
        from test_browser import sample_view

        view = sample_view()
        self.open_page(replace(view, use_cases=()))
        self.assertTrue(self.evaluate("document.querySelector('.overview').hidden"))
        self.assertFalse(self.evaluate("document.getElementById('empty').hidden"))
        # The renderer rejects an unnamed actor. Preserve the field diagnostic.
        unnamed = replace(view.use_cases[0], actor_name='')
        html = self.page.render(replace(view, use_cases=(unnamed,)))
        with self.assertLogs(level='ERROR') as log:
            self.window.web.setHtml(html, self.window.web.url())
            self.await_diagram(1, 'error')
        self.assertIn('actors[0].name', '\n'.join(log.output))
        self.assertIn('actors[0].name', self.evaluate("document.getElementById('diagram-error').textContent"))
        self.assertFalse(self.evaluate("document.getElementById('diagram-error').hidden"))
        self.assertFalse(self.evaluate("Boolean(document.querySelector('#diagram svg'))"))

    def test_bmuml_documentation_diagrams_render_offline(self):
        from skill_source import ROOT, manager
        from test_browser import sample_view

        self.open_page(replace(sample_view(), use_cases=()))
        package = manager.bundle(ROOT, 'bmforge-up-docs')
        examples = {
            'references/usdp/design.md': ['sequence'],
            'references/usdp/testing.md': ['activity'],
            'references/example.md': ['sequence'],
            'assets/scenario.md': ['sequence'],
            'docs/up/SK-01.md': ['sequence'] * 2,
            'docs/up/SK-02.md': ['sequence'] * 2,
            'docs/up/SK-05.md': ['sequence'],
            'docs/up/UC-002.md': ['sequence'],
            'docs/up/UP-01.md': ['sequence'] * 2,
            'docs/up/testing.md': ['sequence'] * 3,
            'pages/bmforge-browser.md': ['sequence'],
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
