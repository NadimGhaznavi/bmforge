"""Exercise the prototype exclusively on a synthetic relay checkout."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch

from PySide6.QtCore import QUrl
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QInputDialog

from bmforge.constants.DDesktop import DDesktop
from bmforge.interface.Localizer import Localizer
from bmforge.interface.RelayProject import RelayProject
from bmforge.interface.RelayWindow import RelayWindow, TextEditor


class RelayFixture(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.root = self.folder / "fixture"
        (self.root / "relay").mkdir(parents=True)
        self.session = self.root / "relay/session"
        self.session.write_text("test session")
        self.listener = self.root / "relay/stunnel.conf"
        self.listener.write_text("test listener")
        self.project = self.reopen()

    def reopen(self):
        return RelayProject(self.root, self.folder / "state")


class ProjectTests(RelayFixture):
    def test_review_external_changes(self):
        self.assertEqual(self.project.changes(), {})
        self.project.persist()
        self.listener.write_text("another listener")
        self.session.write_text("new session")
        (self.root / "notes.md").write_text("note")
        changed = self.reopen().changes()
        self.assertEqual(changed["relay/stunnel.conf"], ["UC-RELAY", "UC-TRUST"])
        self.assertEqual(changed["relay/session"], ["UC-RELAY"])
        self.assertEqual(changed["notes.md"], [])
        with self.assertRaisesRegex(ValueError, "Expected BMSMTP"):
            RelayProject(self.folder)

    def test_protect_files(self):
        self.project.save("notes.md", "new", None)
        with self.assertRaises(FileExistsError):
            self.project.save("notes.md", "erase", None)
        with self.assertRaisesRegex(ValueError, "changed outside"):
            self.project.save("notes.md", "erase", "stale")
        self.assertEqual(self.project.read("notes.md"), "new")
        (self.root / "shortcut").symlink_to(self.folder)
        for path in ("../outside", "/tmp/outside", ".git/config", "shortcut/outside"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.project.save(path, "outside", None)
        self.assertFalse((self.folder / "outside").exists())
        self.session.write_bytes(bytes(5))
        with self.assertRaisesRegex(ValueError, "binary"):
            self.project.read("relay/session")

    def test_review_conflict(self):
        self.project.persist()
        second = self.reopen()
        self.project.state["view"] = "analysis"
        self.project.persist()
        with self.assertRaisesRegex(ValueError, "Another window"):
            second.persist()
        self.assertEqual(self.reopen().state["view"], "analysis")


@unittest.skipUnless(os.environ.get("BMFORGE_GUI_TEST") == "1", "Needs a Qt session")
class WorkspaceTests(RelayFixture):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        super().setUp()
        locale = Localizer(DDesktop.STATIC_DIR / "locales")
        self.window = RelayWindow(self.project, locale, "en")
        self.addCleanup(self.window.close)
        self.window.show()
        self.client = self.folder / "codex"
        self.window.chat.process.setProgram(str(self.client))

    def command(self, body):
        self.client.write_text("#!/usr/bin/python3\nimport sys, pathlib, json, time\n" + body)
        self.client.chmod(0o700)
        self.window.input.setPlainText("What if the reply is lost?")
        self.window.submit()

    def wait_for_reply(self):
        deadline = time.monotonic() + 8
        while self.window.chat.output is not None and time.monotonic() < deadline:
            QTest.qWait(30)
        self.assertIsNone(self.window.chat.output)

    def test_selection_chat_and_handoff(self):
        win = self.window
        win.tabs.setCurrentIndex(2)
        self.assertIn("SMTP", win.details.toPlainText())
        self.command("""args = sys.argv
assert args[args.index('--sandbox')+1] == 'read-only' and '--ephemeral' in args
payload = json.loads(sys.stdin.read().splitlines()[-1])
assert payload['view'] == 'design' and payload['selected'] == 'UC-RELAY'
assert pathlib.Path('relay/session').read_text() == 'test session'
pathlib.Path(args[args.index('--output-last-message')+1]).write_text(json.dumps({
 'answer': 'Unknown <b>outcome</b>', 'view': 'analysis',
 'scenario': 'UC-RELAY', 'proposal': 'Caller owns retry.'
}))""")
        self.wait_for_reply()
        self.assertEqual(win.tabs.currentIndex(), 1, win.status.text())
        self.assertIn("Unknown <b>outcome</b>", win.transcript.toPlainText())
        self.assertEqual(self.project.state["decisions"], [])
        with patch.object(QInputDialog, "getMultiLineText", return_value=("Caller owns retry.", True)):
            win.decide()
        win.follow(QUrl("focus:0"))
        self.assertEqual(win.tabs.currentIndex(), 2)
        win.follow(QUrl("goal:UC-TRUST"))
        win.tabs.setCurrentIndex(3)
        with patch.object(win, "edit") as edit:
            win.follow(QUrl("source:0"))
            edit.assert_called_once_with("scripts/export-client-trust.py")
        win.close()
        saved = self.reopen()
        self.assertEqual(saved.state["scenario"], "UC-TRUST")
        self.assertEqual(saved.state["decisions"][0]["text"], "Caller owns retry.")
        self.assertEqual(len(saved.state["history"]), 2)
        self.assertEqual(saved.changes(), {})

    def test_chat_failure_and_stop(self):
        win = self.window
        win.input.setPlainText("Question")
        win.submit()
        self.wait_for_reply()
        self.assertIn("could not answer", win.status.text())
        self.command("print('fixture offline', file=sys.stderr); sys.exit(2)")
        self.wait_for_reply()
        self.assertIn("fixture offline", win.status.text())
        self.command("pathlib.Path(sys.argv[sys.argv.index('--output-last-message')+1]).write_text('{}')")
        self.wait_for_reply()
        self.assertIn("Invalid reply", win.status.text())
        self.command("time.sleep(8)")
        QTest.qWait(100)
        win.submit()
        self.assertIn("stopped", win.status.text())
        with patch.object(DDesktop, "CHAT_TIMEOUT_MS", 100):
            self.command("time.sleep(8)")
            self.wait_for_reply()
        self.assertIn("timed out", win.status.text())
        self.assertTrue(win.input.toPlainText())
        self.assertEqual(win.state["history"], [])
        self.assertEqual(self.project.changes(), {})

    def test_edit_and_rescan(self):
        win = self.window
        editor = TextEditor(win, "notes.md", None)
        editor.source.setPlainText("Test note")
        self.assertFalse((self.root / "notes.md").exists())
        editor.save()
        self.assertEqual(self.project.read("notes.md"), "Test note")
        self.session.chmod(0o750)
        editor = TextEditor(win, "relay/session", self.project.read("relay/session"))
        editor.source.setPlainText("New session")
        editor.save()
        self.assertEqual(self.session.read_text(), "New session")
        self.assertTrue(os.access(self.session, os.X_OK))
        self.assertEqual(win.show_changes(), {"notes.md": [], "relay/session": ["UC-RELAY"]})
        with patch.object(TextEditor, "exec", return_value=0):
            win.edit("relay/session")
        self.assertEqual(win.state["view"], "implementation")
        self.assertIn("relay/session", win.context.text())
        win.tabs.setCurrentIndex(1)
        self.assertIsNone(win.project.selected_file)
