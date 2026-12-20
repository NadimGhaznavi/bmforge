"""Stage the real package inputs in a disposable Git fixture."""

import importlib.util
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
MANAGER = ROOT / "skills/bmforge/scripts/manage.py"
SPEC = importlib.util.spec_from_file_location("bmforge_skill_manager", MANAGER)
manager = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(manager)


def copy_skill_source(destination):
    entry = destination / manager.ENTRY_DIR
    shutil.copytree(ROOT / manager.ENTRY_DIR, entry, ignore=shutil.ignore_patterns("__pycache__"))
    inputs = {path for name in manager.SKILLS for path in manager.bundle_paths(name).values()}
    for path in inputs:
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, target)
    return entry
