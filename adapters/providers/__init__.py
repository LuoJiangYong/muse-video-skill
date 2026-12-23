"""Auto-discover and register all provider adapters under adapters/providers/."""

from __future__ import annotations

import importlib
import pkgutil
from pathlib import Path


def load_all_providers() -> None:
    pkg_dir = Path(__file__).resolve().parent
    for mod in pkgutil.iter_modules([str(pkg_dir)]):
        if mod.name.startswith("_"):
            continue
        importlib.import_module(f"{__name__}.{mod.name}")


load_all_providers()
