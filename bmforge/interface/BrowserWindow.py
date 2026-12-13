"""A Qt window hosting BMForge's read-only web presentation."""

from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QMainWindow
from PySide6.QtWebEngineWidgets import QWebEngineView

from bmforge.constants.DDesktop import DDesktop
from bmforge.constants.DText import DText
from bmforge.interface.BrowserPage import BrowserPage


class BrowserWindow(QMainWindow):
    def __init__(self, html, localizer, language):
        super().__init__()
        self.setWindowTitle(localizer.text(DText.APP_TITLE, locale=language))
        self.resize(DDesktop.WINDOW_WIDTH, DDesktop.WINDOW_HEIGHT)
        self.web = QWebEngineView(self)
        self.web.setPage(BrowserPage(self.web))
        self.setCentralWidget(self.web)
        self.web.setHtml(html, QUrl.fromLocalFile(str(DDesktop.STATIC_DIR) + "/"))
