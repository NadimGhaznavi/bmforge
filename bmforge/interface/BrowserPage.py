"""Surface embedded renderer errors in the application's diagnostics."""

import logging

from PySide6.QtWebEngineCore import QWebEnginePage


class BrowserPage(QWebEnginePage):
    def javaScriptConsoleMessage(self, level, message, line, source):
        if level == QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel:
            logging.error("%s:%s: %s", source, line, message)
        elif level == QWebEnginePage.JavaScriptConsoleMessageLevel.WarningMessageLevel:
            logging.warning("%s:%s: %s", source, line, message)
