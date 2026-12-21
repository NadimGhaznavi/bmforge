"""Present a model as localized HTML and structured data."""

from dataclasses import asdict
from html import escape
import json

import bmuml

from bmforge.constants.DDesktop import DDesktop
from bmforge.constants.DText import DText


class UseCasePage:
    def __init__(self, localizer, language):
        self.localizer = localizer
        self.language = language

    def render(self, view):
        for name in DDesktop.REQUIRED_ASSETS:
            path = DDesktop.STATIC_DIR / name
            with path.open("rb") as asset:
                if not asset.read(1):
                    raise ValueError(f"Empty browser asset: {path}")
        payload = {
            "model": asdict(view),
            "text": {key.value: self.localizer.text(key, locale=self.language) for key in DText
                     if key not in (DText.STARTUP_ERROR, DText.READY)},
        }
        # Keep application data inert inside the HTML script element.
        data = json.dumps(payload, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
        template = (DDesktop.STATIC_DIR / "index.html").read_text(encoding="utf-8")
        scripts = "\n  ".join(f'<script src="{path.as_uri()}" defer></script>' for path in bmuml.SCRIPTS)
        template = template.replace("__BMUML_STYLE__", bmuml.STYLESHEET.as_uri()).replace("__BMUML_SCRIPTS__", scripts)
        return template.replace("__LANGUAGE__", escape(self.language, quote=True)).replace("__MODEL_DATA__", data)
