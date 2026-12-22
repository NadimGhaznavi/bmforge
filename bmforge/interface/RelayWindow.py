"""Text conversation and a linked, human-reviewed BMSMTP workspace."""
from html import escape
import json
import sys

import bmuml
from PySide6.QtCore import Qt, QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QHBoxLayout, QInputDialog, QLabel,
    QListWidget, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton,
    QSplitter, QTabBar, QTextBrowser, QVBoxLayout, QWidget,
)

from bmforge.constants.DDesktop import DDesktop
from bmforge.interface.BrowserPage import BrowserPage
from bmforge.interface.CodexChat import CodexChat
from bmforge.interface.Localizer import Localizer


def label(value, style="muted"):
    widget = QLabel()
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setText(value)
    widget.setObjectName(style)
    return widget


def button(title, action, primary=False):
    widget = QPushButton(title)
    if primary:
        widget.setObjectName("primary")
    widget.clicked.connect(action)
    return widget


def row(layout, *items):
    line = QHBoxLayout()
    for item in items:
        if item is None:
            line.addStretch()
        else:
            line.addWidget(item)
    layout.addLayout(line)


def panel(splitter):
    body = QWidget()
    layout = QVBoxLayout(body)
    layout.setContentsMargins(20, 18, 20, 18)
    layout.setSpacing(12)
    splitter.addWidget(body)
    return layout


def paragraph(value):
    return '<p style="line-height:135%">' + escape(value).replace("\n", "<br>") + "</p>"


def heading(value):
    return '<p style="color:#ffab55;font-weight:bold">' + escape(value) + '</p>'


def link(action, value):
    return f'<a style="color:#93c2ff" href="{action}">{escape(value)}</a>'


class TextEditor(QDialog):
    def __init__(self, owner, name, original):
        super().__init__(owner)
        self.name = name
        self.original = original
        self.workspace = owner
        self.setWindowTitle(name)
        self.resize(940, 670)
        layout = QVBoxLayout(self)
        self.source = QPlainTextEdit()
        self.source.setObjectName("source")
        self.source.setPlainText(original or "")
        self.source.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        row(layout, label(name, "heading"), None, button(owner.t("save"), self.save, True))
        layout.addWidget(self.source)

    def save(self):
        text = self.source.toPlainText()
        if self.original and "\r\n" in self.original:
            text = text.replace("\n", "\r\n")
        try:
            self.workspace.project.save(self.name, text, self.original)
        except (OSError, ValueError) as error:
            self.workspace.problem(error)
            return
        self.accept()

    def reject(self):
        if self.source.document().isModified() and QMessageBox.question(
                self, self.workspace.t("editor"), self.workspace.t("discard")) != QMessageBox.Yes:
            return
        super().reject()


class RelayWindow(QMainWindow):
    def __init__(self, project, localizer, language):
        super().__init__()
        self.project = project
        self.state = project.state
        self.t = lambda key, **values: localizer.text("workspace." + key, locale=language, **values)
        self.chat = CodexChat(project, self)
        self.chat.answered.connect(self.answer)
        self.chat.failed.connect(self.failure)
        self.setWindowTitle("BMForge  ·  BMSMTP")
        self.resize(1360, 890)
        self.setMinimumSize(980, 620)
        self.setStyleSheet((DDesktop.STATIC_DIR / "workspace.qss").read_text())
        main = QWidget()
        self.setCentralWidget(main)
        layout = QVBoxLayout(main)
        layout.setContentsMargins(15, 12, 15, 8)
        self.scan_button = button(self.t("scan"), self.review)
        row(layout, label("BMForge", "brand"), label(self.t("current")), None,
            button(self.t("open"), self.open_file), button(self.t("new"), self.new_file),
            self.scan_button)
        split = QSplitter()
        split.setChildrenCollapsible(False)
        layout.addWidget(split)
        left = panel(split)
        self.clear = button(self.t("clear"), self.clear_chat)
        row(left, label(self.t("chat"), "heading"), None, self.clear)
        self.transcript = QTextBrowser()
        self.transcript.setOpenLinks(False)
        self.transcript.anchorClicked.connect(self.follow)
        left.addWidget(self.transcript, 1)
        self.context = label("", "context")
        self.context.setWordWrap(True)
        left.addWidget(self.context)
        self.input = QPlainTextEdit()
        self.input.setPlaceholderText(self.t("question"))
        self.input.setFixedHeight(102)
        left.addWidget(self.input)
        self.status = label(self.t("ready"))
        self.status.setWordWrap(True)
        self.send = button(self.t("send"), self.submit, True)
        row(left, self.status, None, self.send)

        right = panel(split)
        self.scenarios = QComboBox()
        for key, case in project.cases.items():
            self.scenarios.addItem(case["goal"], key)
        right.addWidget(self.scenarios)
        self.tabs = QTabBar()
        for view in DDesktop.VIEWS:
            self.tabs.addTab(self.t(view))
        right.addWidget(self.tabs)
        self.details = QTextBrowser()
        self.details.setOpenLinks(False)
        self.details.anchorClicked.connect(self.follow)
        right.addWidget(self.details, 2)
        self.content = right
        self.diagram = QWebEngineView()
        self.diagram.setPage(BrowserPage(self.diagram))
        right.addWidget(self.diagram, 2)
        self.trace = label("", "context")
        row(right, self.trace, None, button(self.t("decision"), self.decide))
        split.setSizes([485, 825])
        layout.addWidget(label(str(project.root)))
        self.scenarios.currentIndexChanged.connect(self.select)
        self.tabs.currentChanged.connect(self.select)
        self.focus_view(self.state["scenario"], self.state["view"])
        self.render_chat()

    def problem(self, error):
        QMessageBox.warning(self, self.t("problem"), str(error))

    def persist(self):
        try:
            self.project.persist()
            return True
        except (OSError, ValueError) as error:
            self.problem(error)
            return False

    def focus_view(self, scenario, view):
        self.scenarios.blockSignals(True)
        self.scenarios.setCurrentIndex(self.scenarios.findData(scenario))
        self.scenarios.blockSignals(False)
        self.tabs.blockSignals(True)
        self.tabs.setCurrentIndex(DDesktop.VIEWS.index(view))
        self.tabs.blockSignals(False)
        self.select()

    def select(self):
        key = self.scenarios.currentData()
        view = DDesktop.VIEWS[self.tabs.currentIndex()]
        if (key, view) != (self.state["scenario"], self.state["view"]):
            self.project.selected_file = None
        self.state.update(scenario=key, view=view)
        case = self.project.cases[key]
        self.context.setText(self.t("context", scenario=key, view=self.t(view)) +
                             ("  /  " + self.project.selected_file if self.project.selected_file else ""))
        self.trace.setText(f'{key}   /   {self.t("draft")}')
        parts = []
        if view == "use":
            parts += [heading(case["actor"]), paragraph(case["outcome"]),
                      heading(self.t("alternate")), paragraph(case["exception"])]
        elif view == "analysis":
            for title, responsibility in case["analysis"]:
                parts += [heading(title), paragraph(responsibility)]
        elif view == "design":
            parts += [heading(self.t("design")), paragraph(case["design"])]
        else:
            parts.append(heading(self.t("links")))
            for index, path in enumerate(case["files"]):
                anchor = link(f"source:{index}", path)
                if not (self.project.root / path).is_file():
                    anchor += " · " + self.t("missing")
                parts.append(f"<p>{anchor}</p>")
        decisions = [item for item in self.state["decisions"] if item["scenario"] == key]
        if decisions:
            parts.append(heading(self.t("decisions")))
            parts.extend(paragraph(d["text"]) for d in decisions)
        parts.append(heading(self.t("related")))
        parts.append(" &nbsp; · &nbsp; ".join(link("goal:" + item, self.project.cases[item]["goal"])
                                            for item in case["related"]))
        self.details.setHtml("".join(parts))
        self.content.setStretchFactor(self.diagram, 4 if view == "design" else 2)
        self.diagram.setVisible(view in ("use", "design"))
        if view in ("use", "design"):
            self.draw(case, view)

    def draw(self, case, view):
        if view == "use":
            model = {"type": "use-case", "title": case["goal"],
                     "subject": {"id": "relay", "name": "BMSMTP"},
                     "actors": [{"id": "a", "name": case["actor"]}],
                     "useCases": [{"id": "u", "name": case["goal"]}],
                     "relationships": [{"type": "association", "id": "r", "source": "a", "target": "u"}]}
        else:
            a, b, c, *actions = case["exchange"]
            model = {"type": "sequence", "title": case["goal"],
                     "lifelines": [{"id": key, "name": name} for key, name in zip("abc", (a, b, c))],
                     "messages": [{"id": f"m{i}", "from": ends[0], "to": ends[1], "label": action,
                                   **({"kind": "reply"} if i > 1 else {})}
                                  for i, (ends, action) in enumerate(zip(("ab", "bc", "cb", "ba"), actions))]}
        scripts = "".join(f'<script src="{path.as_uri()}"></script>' for path in bmuml.SCRIPTS)
        data = json.dumps(model).replace("<", "\\u003c")
        self.diagram.setHtml(f"""<!doctype html><meta charset="utf-8">
            <link rel="stylesheet" href="{bmuml.STYLESHEET.as_uri()}">
            <style>body{{margin:0;background:#10151e;color:white}}#diagram{{height:98vh}}</style>
            {scripts}<div id="diagram"></div><script>
            const host=document.getElementById("diagram");
            try {{bmuml.render(host,{data});host.dataset.ready="true"}}
            catch(e){{host.textContent=e.message;console.error(e.message)}}
            </script>""", QUrl.fromLocalFile(str(DDesktop.STATIC_DIR) + "/"))

    def follow(self, url):
        if url.scheme() == "goal":
            self.focus_view(url.path(), self.state["view"])
        elif url.scheme() == "source":
            self.edit(self.project.cases[self.state["scenario"]]["files"][int(url.path())])
        elif url.scheme() == "focus":
            item = self.state["history"][int(url.path())]
            self.focus_view(item["scenario"], item["view"])

    def render_chat(self):
        history = self.state["history"]
        parts = [] if history else [heading("BMSMTP"), paragraph(self.t("hello"))]
        for index, item in enumerate(history):
            parts += [heading(self.t(item["role"])), paragraph(item["text"])]
            if item.get("proposal"):
                parts += [heading(self.t("proposal")), paragraph(item["proposal"])]
            parts.append(link(f"focus:{index}", self.t("focus", scenario=item["scenario"],
                                                       view=self.t(item["view"]))))
        self.transcript.setHtml("".join(parts))
        bar = self.transcript.verticalScrollBar()
        bar.setValue(bar.maximum())

    def clear_chat(self):
        if QMessageBox.question(self, self.t("clear"), self.t("confirm")) == QMessageBox.Yes:
            self.state["history"].clear()
            self.persist()
            self.render_chat()

    def submit(self):
        if self.chat.output is not None:
            self.chat.stop(self.t("cancelled"))
            return
        question = self.input.toPlainText().strip()
        if not question:
            return
        self.pending = dict(role="you", text=question, scenario=self.state["scenario"], view=self.state["view"])
        self.send.setText(self.t("stop"))
        self.status.setText(self.t("waiting"))
        self.clear.setEnabled(False)
        self.input.setReadOnly(True)
        self.chat.ask(question)

    def reset_chat(self):
        self.send.setText(self.t("send"))
        self.clear.setEnabled(True)
        self.input.setReadOnly(False)

    def failure(self, detail):
        self.reset_chat()
        self.status.setText(self.t("failed", detail=detail))

    def answer(self, reply):
        self.reset_chat()
        self.status.setText(self.t("ready"))
        self.input.clear()
        item = dict(role="assistant", text=reply["answer"], scenario=reply["scenario"],
                    view=reply["view"], proposal=reply["proposal"])
        self.state["history"].extend([self.pending, item])
        if (self.state["scenario"], self.state["view"]) == (self.pending["scenario"], self.pending["view"]):
            self.focus_view(item["scenario"], item["view"])
        self.persist()
        self.render_chat()

    def decide(self):
        key = self.state["scenario"]
        proposal = next((entry["proposal"] for entry in reversed(self.state["history"])
                         if entry["scenario"] == key and entry.get("proposal")), "")
        text, ok = QInputDialog.getMultiLineText(self, self.t("decision"), self.project.cases[key]["goal"], proposal)
        if ok and text.strip():
            self.state["decisions"].append(dict(scenario=key, view=self.state["view"], text=text.strip()))
            if not self.persist():
                self.state["decisions"].pop()
            self.select()

    def edit(self, name, new=False):
        try:
            self.project.path(name)
            original = None if new else self.project.read(name)
        except (OSError, ValueError) as error:
            self.problem(error)
            return
        saved = TextEditor(self, name, original).exec()
        if saved or not new:
            cases = [key for key, case in self.project.cases.items() if name in case["files"]]
            current = self.state["scenario"]
            self.focus_view(cases[0] if cases and current not in cases else current, "implementation")
            self.project.selected_file = name
            self.select()
        if saved:
            self.show_changes()

    def open_file(self):
        try:
            paths = sorted(self.project.scan())
        except OSError as error:
            self.problem(error)
            return
        if paths:
            path, ok = QInputDialog.getItem(self, self.t("open"), self.t("file"), paths, editable=False)
            if ok:
                self.edit(path)

    def new_file(self):
        path, ok = QInputDialog.getText(self, self.t("new"), self.t("file_name"))
        if ok and path.strip():
            self.edit(path.strip(), True)

    def show_changes(self):
        try:
            changed = self.project.changes()
        except OSError as error:
            self.problem(error)
            return None
        self.scan_button.setText(self.t("changed", count=len(changed)) if changed else self.t("scan"))
        return changed

    def review(self):
        changed = self.show_changes()
        if changed is None:
            return
        if not changed:
            QMessageBox.information(self, self.t("review"), self.t("clean"))
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(self.t("review"))
        dialog.resize(720, 430)
        layout = QVBoxLayout(dialog)
        intro = label(self.t("baseline"))
        intro.setWordWrap(True)
        layout.addWidget(intro)
        rows = QListWidget()
        for name, goals in changed.items():
            rows.addItem(name + "   →   " + (", ".join(goals) or self.t("unlinked")))
        layout.addWidget(rows)
        rows.setCurrentRow(0)
        row(layout, button(self.t("reviewed"), dialog.accept),
            button(self.t("open"), lambda: dialog.done(2)))
        result = dialog.exec()
        name = list(changed)[rows.currentRow()]
        if result == 2:
            if changed[name]:
                self.focus_view(changed[name][0], "implementation")
            if name in self.project.files:
                self.edit(name)
        elif result == QDialog.Accepted:
            baseline = self.state["baseline"]
            if name in self.project.files:
                baseline[name] = self.project.files[name]
            else:
                baseline.pop(name)
            self.persist()
            self.show_changes()

    def closeEvent(self, event):
        self.chat.stop(self.t("cancelled"))
        if self.persist() or QMessageBox.question(self, self.t("problem"), self.t("discard")) == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()


def launch(project, language, check):
    localizer = Localizer(DDesktop.STATIC_DIR / "locales")
    if check:
        print(localizer.text("workspace.check", locale=language, count=len(project.cases)))
        return 0
    app = QApplication([sys.argv[0]])
    window = RelayWindow(project, localizer, language)
    window.show()
    return app.exec()
