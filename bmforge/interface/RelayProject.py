"""Bounded project file access and checkout-local review identity."""
import json
import os
from pathlib import Path

from PySide6.QtCore import QCryptographicHash, QIODevice, QSaveFile, QStandardPaths

from bmforge.constants.DDesktop import DDesktop


def digest(data):
    return bytes(QCryptographicHash.hash(data, QCryptographicHash.Algorithm.Sha256).toHex()).decode()


def replace_file(path, data):
    target = QSaveFile(str(path))
    if not target.open(QIODevice.OpenModeFlag.WriteOnly):
        raise OSError(target.errorString())
    if target.write(data) != len(data) or not target.commit():
        raise OSError(target.errorString())


class RelayProject:
    def __init__(self, root, storage=None):
        self.root = Path(root).resolve(strict=True)
        self.cases = json.loads((DDesktop.STATIC_DIR / "relay.json").read_text(encoding="utf-8"))
        for path in ("relay/session", "relay/stunnel.conf"):
            if not self.path(path).is_file():
                raise ValueError(f"Expected BMSMTP project file {path}")
        folder = storage or Path(QStandardPaths.writableLocation(QStandardPaths.GenericDataLocation)) / "bmforge"
        self.state_file = folder / "reviews" / (digest(os.fsencode(self.root)) + ".json")
        self.selected_file = None
        self.files = self.scan()
        self.state = {"baseline": self.files.copy(), "history": [], "decisions": [],
                      "scenario": next(iter(self.cases)), "view": "use"}
        self.original = self.state_file.read_bytes() if self.state_file.exists() else None
        if self.original is not None:
            self.state = json.loads(self.original)

    def persist(self):
        self.state_file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        data = json.dumps(self.state, ensure_ascii=False, indent=2).encode()
        if self.original is not None and self.state_file.read_bytes() != self.original:
            raise ValueError("Another window changed this review. Reopen it before saving.")
        if self.original is None:
            with self.state_file.open("xb") as out:
                os.fchmod(out.fileno(), 0o600)
                out.write(data)
        else:
            replace_file(self.state_file, data)
        self.original = data

    def path(self, name):
        relative = Path(name)
        if relative.is_absolute() or not relative.parts or any(
                part.startswith(".") or part == "__pycache__" for part in relative.parts):
            raise ValueError(f"Expected a visible path inside the project: {name}")
        path = self.root
        for part in relative.parts:
            path = path / part
            if path.is_symlink():
                raise ValueError(f"Cannot follow a symlink: {name}")
        return path

    def read(self, name):
        path = self.path(name)
        if not path.is_file() or path.stat().st_size > DDesktop.EDITOR_LIMIT:
            raise ValueError(f"Expected a regular text file up to 1 MiB: {name}")
        data = path.read_bytes()
        if b"\x00" in data:
            raise ValueError(f"Cannot edit a binary file: {name}")
        return data.decode("utf-8")

    def save(self, name, text, original):
        path = self.path(name)
        data = text.encode("utf-8")
        if len(data) > DDesktop.EDITOR_LIMIT or "\x00" in text:
            raise ValueError("Expected UTF-8 text up to 1 MiB.")
        if original is None:
            with path.open("xb") as output:
                output.write(data)
        else:
            if self.read(name) != original:
                raise ValueError(f"File changed outside this editor. Reopen before saving: {name}")
            replace_file(path, data)

    def scan(self):
        snapshot = {}
        def fail(error):
            raise error
        for folder, dirs, names in os.walk(self.root, onerror=fail):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]
            for name in names:
                path = Path(folder) / name
                if name.startswith(".") or path.is_symlink() or not path.is_file():
                    continue
                if path.stat().st_size <= DDesktop.EDITOR_LIMIT:
                    snapshot[path.relative_to(self.root).as_posix()] = digest(path.read_bytes())
        return snapshot

    def changes(self):
        self.files = self.scan()
        baseline = self.state["baseline"]
        return {name: [key for key, case in self.cases.items() if name in case["files"]]
                for name in sorted(self.files.keys() | baseline.keys())
                if self.files.get(name) != baseline.get(name)}
