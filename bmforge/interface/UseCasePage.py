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

    @staticmethod
    def check_assets():
        marker = DDesktop.BMUML_DIR / ".deployment-version"
        version = marker.read_text(encoding="utf-8").strip()
        if version != DDesktop.BMUML_VERSION:
            raise ValueError(f"{marker}: expected BMUml {DDesktop.BMUML_VERSION}, found {version!r}")
        for directory, files in ((DDesktop.STATIC_DIR, DDesktop.REQUIRED_ASSETS),
                                 (DDesktop.BMUML_DIR, DDesktop.BMUML_ASSETS.values())):
            for relative in files:
                path = directory / relative
                with path.open("rb") as asset:
                    if not asset.read(1):
                        raise ValueError(f"Empty browser asset: {path}")

    def render(self, view):
        self.check_assets()
        payload = {
            "model": asdict(view),
            "bmumlVersion": DDesktop.BMUML_VERSION,
            "text": {key.value: self.localizer.text(key, locale=self.language) for key in DText
                     if key not in (DText.STARTUP_ERROR, DText.READY)},
        }
        # Keep application data inert inside the HTML script element.
        data = json.dumps(payload, ensure_ascii=True).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
        template = (DDesktop.STATIC_DIR / "index.html").read_text(encoding="utf-8")
        for token, relative in DDesktop.BMUML_ASSETS.items():
            template = template.replace(token, (DDesktop.BMUML_DIR / relative).as_uri())
        return template.replace("__LANGUAGE__", escape(self.language, quote=True)).replace("__MODEL_DATA__", data)
