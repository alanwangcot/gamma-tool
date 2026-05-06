#!/usr/bin/env python3
"""Application entry point for gamma-hotkey."""

import io
import os
import sys
import tkinter as tk
import ctypes

from gamma_hotkey import GammaHotkeyApp


def _set_windows_app_id() -> None:
    """Set a custom AppUserModelID so taskbar uses app identity."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "gamma-hotkey.app"
        )
    except Exception:
        pass


def _is_admin() -> bool:
    """Return True when process is running elevated on Windows."""
    if sys.platform != "win32":
        return True
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _ensure_admin() -> None:
    """Relaunch as administrator when needed (Windows only)."""
    if sys.platform != "win32" or _is_admin():
        return
    params = " ".join(f'"{arg}"' for arg in sys.argv[1:])
    try:
        ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",
            sys.executable,
            params,
            None,
            1,
        )
    except Exception:
        return
    sys.exit(0)


def main() -> None:
    """Initialize Tk and run the application."""
    _ensure_admin()
    _set_windows_app_id()

    # Suppress libpng "known incorrect sRGB profile" warning from Tk init
    old_stderr = sys.stderr
    sys.stderr = io.StringIO()
    root = tk.Tk()
    sys.stderr = old_stderr
    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
    if os.path.exists(icon_path):
        try:
            root.iconbitmap(icon_path)
        except tk.TclError:
            pass

    GammaHotkeyApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
