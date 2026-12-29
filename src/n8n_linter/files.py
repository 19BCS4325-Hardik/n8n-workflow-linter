"""Finds the files to check."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path


def json_files(folder: Path) -> Iterator[Path]:
    """All JSON files in a folder and its subfolders, in a stable order."""
    for current, folders, files in os.walk(folder):
        # Changing the list in place keeps os.walk out of the folders that were removed.
        folders[:] = sorted(f for f in folders if not f.startswith(".") and f != "node_modules")
        for name in sorted(files):
            if name.lower().endswith(".json") and not name.startswith("."):
                yield Path(current, name)
