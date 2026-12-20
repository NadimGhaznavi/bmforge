"""Portable dependency analysis and release deployment helpers."""

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


@contextmanager
def atomic_output(destination: Path):
    """Stage beside the destination without claiming an existing .tmp file."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as staging:
        temporary = Path(staging) / destination.name
        yield temporary
        temporary.replace(destination)
