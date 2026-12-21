"""Paths and fixed identifiers owned by the initial desktop increment."""

from pathlib import Path
from typing import Final


class DDesktop:
    PROJECT_ID: Final[str] = "bmforge"
    PACKAGE_DIR: Final[Path] = Path(__file__).resolve().parents[1]
    STATIC_DIR: Final[Path] = PACKAGE_DIR / "ui"
    LOCALES_DIR: Final[Path] = PACKAGE_DIR / "locales"
    BMUML_DIR: Final[Path] = Path("/opt/prod/bmuml")
    BMUML_VERSION: Final[str] = "1.1.0"
    BMUML_ASSETS: Final[dict[str, str]] = {
        "__BMUML_STYLE__": "bmuml/bmuml.css",
        "__BMUML_ENGINE__": "bmuml/vendor/cytoscape-3.34.3.min.js",
        "__BMUML_SCRIPT__": "bmuml/bmuml.js",
    }
    WINDOW_WIDTH: Final[int] = 1280
    WINDOW_HEIGHT: Final[int] = 900
    REQUIRED_ASSETS: Final[tuple[str, ...]] = ("index.html", "style.css", "app.js")
