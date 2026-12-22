"""Paths and fixed identifiers owned by the initial desktop increment."""

from pathlib import Path
from typing import Final


class DDesktop:
    PROJECT_ID: Final[str] = "bmforge"
    PACKAGE_DIR: Final[Path] = Path(__file__).resolve().parents[1]
    STATIC_DIR: Final[Path] = PACKAGE_DIR / "ui"
    LOCALES_DIR: Final[Path] = PACKAGE_DIR / "locales"
    WINDOW_WIDTH: Final[int] = 1280
    WINDOW_HEIGHT: Final[int] = 900
    REQUIRED_ASSETS: Final[tuple[str, ...]] = ("index.html", "style.css", "app.js")
    VIEWS = ("use", "analysis", "design", "implementation")
    EDITOR_LIMIT = 1024 * 1024
    CHAT_TIMEOUT_MS = 180000
