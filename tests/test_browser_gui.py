"""Opt-in real Qt WebEngine/Mermaid integration, including keyboard navigation."""

from dataclasses import replace
import json
import os
from pathlib import Path
import time
import unittest


@unittest.skipUnless(os.environ.get('BMFORGE_GUI_TEST') == '1', 'Set BMFORGE_GUI_TEST=1 in a desktop session')
class BrowserGuiTests(unittest.TestCase):
    def test_local_diagram_and_read_only_use_case_navigation(self):
        from PySide6.QtCore import QEventLoop, QTimer, Qt
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QApplication
        from bmforge.constants.DDesktop import DDesktop
        from bmforge.interface.BrowserWindow import BrowserWindow
        from bmforge.interface.Localizer import Localizer
        from bmforge.interface.UseCasePage import UseCasePage
        from test_browser import sample_view

        app = QApplication.instance() or QApplication([])
        localizer = Localizer(DDesktop.LOCALES_DIR)
        view = sample_view()
        if os.environ.get('BMFORGE_TEST_CONFIG'):
            from bmforge.interface.Configuration import Configuration
            from bmforge.interface.DbMgr import DbMgr
            from bmforge.interface.UseCaseDb import UseCaseDb
            with DbMgr(**Configuration(os.environ['BMFORGE_TEST_CONFIG']).database) as database:
                view = UseCaseDb(database).load('bmforge')
        window = BrowserWindow(UseCasePage(localizer, 'en').render(view), localizer, 'en')
        self.addCleanup(window.close)
        window.show()

        def evaluate(script):
            values = []
            loop = QEventLoop()
            window.web.page().runJavaScript(script, 0, lambda value: (values.append(value), loop.quit()))
            QTimer.singleShot(2000, loop.quit)
            loop.exec()
            self.assertTrue(values, 'JavaScript did not answer')
            return values[0]

        def await_diagram(expected_cases=1):
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                state = evaluate("document.getElementById('diagram')?.dataset.renderState")
                count = evaluate("document.querySelectorAll('.case-button').length")
                if state in ('ready', 'error') and count == expected_cases:
                    self.assertEqual(state, 'ready', evaluate("document.getElementById('diagram-error').textContent"))
                    return
                QTest.qWait(100)
            self.fail('The local Mermaid diagram did not render')

        await_diagram()
        self.assertTrue(evaluate("Boolean(document.querySelector('#diagram svg'))"))
        self.assertEqual(evaluate("document.getElementById('case-title').textContent"), 'Browse use cases')
        screenshot = os.environ.get('BMFORGE_GUI_SCREENSHOT')
        if screenshot:
            QTest.qWait(500)
            self.assertTrue(window.grab().save(str(Path(screenshot).resolve())))

        # A second in-memory test record exercises navigation without changing MariaDB.
        second = replace(view.use_cases[0], id='UC-002', title='Inspect "details"',
                         actor_id='reviewer', actor_name='Reviewer', goal='<script>inert data</script>',
                         precondition='A review is open', basic_flow=('Select', 'Compare'),
                         postcondition='The reviewer has read the differences')
        window.web.setHtml(UseCasePage(localizer, 'en').render(replace(view, use_cases=(*view.use_cases, second))),
                           window.web.url())
        await_diagram(expected_cases=2)
        evaluate("document.querySelectorAll('.case-button')[1].focus()")
        QTest.keyClick(window.web.focusProxy(), Qt.Key.Key_Space)
        QTest.qWait(100)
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
        window.close()
        app.processEvents()


if __name__ == '__main__':
    unittest.main()
