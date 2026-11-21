"""Present a model as localized HTML and structured data."""

from dataclasses import asdict
from html import escape
import json

from bmforge.constants.DDesktop import DDesktop
from bmforge.constants.DText import DText


class UseCasePage:
    def __init__(self, localizer, language):
        self.localizer = localizer
        self.language = language

    def render(self, view):
        for relative in DDesktop.REQUIRED_ASSETS:
            if not (DDesktop.STATIC_DIR / relative).is_file():
                raise FileNotFoundError(DDesktop.STATIC_DIR / relative)
        payload = {
            "model": asdict(view),
            "text": {key.value: self.localizer.text(key, locale=self.language) for key in DText
                     if key not in (DText.STARTUP_ERROR, DText.READY)},
        }
        # Keep application data inert inside the HTML script element.
        data = json.dumps(payload, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
        template = (DDesktop.STATIC_DIR / "index.html").read_text(encoding="utf-8")
        return template.replace("__LANGUAGE__", escape(self.language, quote=True)).replace("__MODEL_DATA__", data)
