"""Source fixture for the browser installer and offline lifecycle."""

import importlib.util
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


installer = load('bmforge_installation', ROOT / 'scripts/install.py')


def copy_checkout(checkout):
    """Include development scripts so the installer must select its own payload."""
    checkout.mkdir()
    for name in (*installer.COPY_TREES, 'scripts'):
        shutil.copytree(ROOT / name, checkout / name,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    for name in (*installer.COPY_FILES, 'requirements.txt'):
        if not name.startswith('scripts/'):
            (checkout / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, checkout / name)
