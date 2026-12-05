"""Optional bridge to the separately installed nature-figure audit scripts.

Set NATURE_FIGURE_SCRIPTS to the directory containing
audit_figure_collisions.py and audit_panel_alignment.py.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path


def scripts_dir() -> Path | None:
    value = os.environ.get("NATURE_FIGURE_SCRIPTS")
    return Path(value).expanduser().resolve() if value else None


def load_module(filename: str, module_name: str):
    directory = scripts_dir()
    if directory is None:
        return None
    path = directory / filename
    if not path.exists():
        raise RuntimeError(f"NATURE_FIGURE_SCRIPTS does not contain {filename}: {directory}")
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def require_collision_audit():
    module = load_module("audit_figure_collisions.py", "nature_figure_collision_audit")
    if module is None:
        raise RuntimeError(
            "Collision audit is optional. Install nature-figure and set NATURE_FIGURE_SCRIPTS "
            "to its scripts directory, or inspect the PDF manually."
        )
    return module


def require_alignment_audit():
    module = load_module("audit_panel_alignment.py", "nature_figure_panel_alignment")
    if module is None:
        raise RuntimeError(
            "Panel alignment requires nature-figure. Set NATURE_FIGURE_SCRIPTS to its scripts directory."
        )
    return module
