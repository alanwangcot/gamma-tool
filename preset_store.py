"""Preset persistence for gamma-hotkey."""

import json
import os
import sys


def _get_data_dir():
    """Return writable folder for app data.

    - Source mode: project directory (keeps current behavior)
    - Frozen EXE mode: executable directory
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


PRESETS_FILE = os.path.join(_get_data_dir(), "presets.json")


def load_presets():
    """Load presets from disk, returning an empty list on errors."""
    if os.path.exists(PRESETS_FILE):
        try:
            with open(PRESETS_FILE, "r", encoding="utf-8") as file_handle:
                return json.load(file_handle)
        except (json.JSONDecodeError, OSError):
            pass
    return []


def save_presets(presets):
    """Persist presets to disk."""
    with open(PRESETS_FILE, "w", encoding="utf-8") as file_handle:
        json.dump(presets, file_handle, indent=2)
