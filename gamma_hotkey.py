#!/usr/bin/env python3
"""gamma-hotkey: GUI tool for display gamma, brightness, and contrast with hotkey presets."""

import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from display_api import (
    DEFAULT_BRIGHTNESS,
    DEFAULT_CONTRAST,
    DEFAULT_GAMMA,
    BRIGHTNESS_MIN,
    BRIGHTNESS_MAX,
    CONTRAST_MIN,
    CONTRAST_MAX,
    GAMMA_MIN,
    GAMMA_MAX,
    apply_to_monitors,
    get_displays,
    reset_monitors,
)
from localization import STRINGS, detect_language
from preset_store import load_presets, save_presets
from hotkey_service import capture_hotkey_combo
from ui_components import Tooltip

try:
    import keyboard
except ImportError:
    print("Error: 'keyboard' package required. Install with: pip install keyboard")
    sys.exit(1)


# Active string table and language key
_current_lang = detect_language()
S = STRINGS[_current_lang]


# ---------------------------------------------------------------------------
# Main GUI application
# ---------------------------------------------------------------------------


class GammaHotkeyApp:

    def __init__(self, root):
        self.root = root
        self.root.title(S["window_title"])
        self.root.resizable(False, False)

        self.displays = get_displays()
        if not self.displays:
            messagebox.showerror(S["error"], S["no_displays"])
            sys.exit(1)

        self.presets = load_presets()
        self.registered_hotkeys = {}        # hotkey_str -> keyboard handler
        self._capture_cancel = threading.Event()  # cancel signal for hotkey capture

        self._build_ui()
        self._register_all_hotkeys()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ---- UI construction ---------------------------------------------------

    def _build_ui(self):
        style = ttk.Style()
        style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"))

        self.main_frame = ttk.Frame(self.root, padding=15)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self._build_preset_section(self.main_frame)
        self._build_slider_section(self.main_frame)
        self._build_button_bar(self.main_frame)
        self._build_status_bar(self.main_frame)

        self._refresh_preset_list()

    # -- Preset section --

    def _build_preset_section(self, parent):
        frame = ttk.LabelFrame(parent, text=S["presets"], padding=10)
        frame.pack(fill=tk.X, pady=(0, 10))

        # Row 1: dropdown + buttons
        row1 = ttk.Frame(frame)
        row1.pack(fill=tk.X, pady=(0, 6))

        ttk.Label(row1, text=S["preset"]).pack(side=tk.LEFT)
        self.preset_var = tk.StringVar()
        self.preset_combo = ttk.Combobox(
            row1, textvariable=self.preset_var, state="readonly", width=25,
        )
        self.preset_combo.pack(side=tk.LEFT, padx=(5, 10))
        self.preset_combo.bind("<<ComboboxSelected>>", self._on_preset_selected)

        ttk.Button(row1, text=S["save"], command=self._save_preset).pack(side=tk.LEFT, padx=2)
        ttk.Button(row1, text=S["save_as"], command=self._save_preset_as).pack(side=tk.LEFT, padx=2)
        ttk.Button(row1, text=S["delete"], command=self._delete_preset).pack(side=tk.LEFT, padx=2)

        # Row 2: hotkey
        row2 = ttk.Frame(frame)
        row2.pack(fill=tk.X, pady=(0, 6))

        ttk.Label(row2, text=S["hotkey"]).pack(side=tk.LEFT)
        self.hotkey_var = tk.StringVar(value=S["none_hotkey"])
        self.hotkey_display = ttk.Label(
            row2, textvariable=self.hotkey_var, width=22,
            relief="sunken", anchor="center",
        )
        self.hotkey_display.pack(side=tk.LEFT, padx=(5, 10))
        self.set_hotkey_btn = ttk.Button(row2, text=S["set_hotkey"], command=self._set_hotkey)
        self.set_hotkey_btn.pack(side=tk.LEFT, padx=2)
        ttk.Button(row2, text=S["clear"], command=self._clear_hotkey).pack(side=tk.LEFT, padx=2)

        # Row 3: monitor
        row3 = ttk.Frame(frame)
        row3.pack(fill=tk.X)

        ttk.Label(row3, text=S["monitor"]).pack(side=tk.LEFT)
        self.monitor_var = tk.StringVar()
        monitor_choices = [S["all_monitors"]] + [
            f"{idx}: {desc}" for idx, _, desc in self.displays
        ]
        self.monitor_combo = ttk.Combobox(
            row3, textvariable=self.monitor_var,
            state="readonly", values=monitor_choices, width=38,
        )
        self.monitor_combo.current(0)
        self.monitor_combo.pack(side=tk.LEFT, padx=(5, 0))

    # -- Slider section --

    def _build_slider_section(self, parent):
        frame = ttk.LabelFrame(parent, text=S["display_settings"], padding=10)
        frame.pack(fill=tk.X, pady=(0, 10))

        self.brightness_var = tk.DoubleVar(value=DEFAULT_BRIGHTNESS)
        self.contrast_var = tk.DoubleVar(value=DEFAULT_CONTRAST)
        self.gamma_var = tk.DoubleVar(value=DEFAULT_GAMMA)

        self.brightness_val_lbl = self._make_slider_row(
            frame, S["brightness"], S["tip_brightness"],
            self.brightness_var, BRIGHTNESS_MIN, BRIGHTNESS_MAX,
            fmt=lambda v: f"{v:.0f}%",
        )
        self.contrast_val_lbl = self._make_slider_row(
            frame, S["contrast"], S["tip_contrast"],
            self.contrast_var, CONTRAST_MIN, CONTRAST_MAX,
            fmt=lambda v: f"{v:.0f}%",
        )
        self.gamma_val_lbl = self._make_slider_row(
            frame, S["gamma"], S["tip_gamma"],
            self.gamma_var, GAMMA_MIN, GAMMA_MAX,
            fmt=lambda v: f"{v:.2f}", last=True,
        )

    def _make_slider_row(self, parent, label_text, tip_text, var, lo, hi, fmt, last=False):
        row = ttk.Frame(parent)
        row.pack(fill=tk.X, pady=(0, 0 if last else 8))

        lbl = ttk.Label(row, text=label_text, width=10)
        lbl.pack(side=tk.LEFT)
        Tooltip(lbl, tip_text)

        scale = ttk.Scale(
            row, from_=lo, to=hi, variable=var,
            orient=tk.HORIZONTAL, command=lambda _: self._on_slider_change(),
        )
        scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self._patch_scale(scale, var, lo, hi)

        val_lbl = ttk.Label(row, text=fmt(var.get()), width=7, anchor="e")
        val_lbl.pack(side=tk.LEFT)

        return val_lbl

    def _patch_scale(self, scale, var, lo, hi):
        """Fix ttk.Scale so clicking the trough moves the slider directly
        to the click position instead of jumping around wildly."""
        dragging = [False]

        def _set_from_x(x):
            width = scale.winfo_width()
            pad = 8  # approximate trough padding in pixels
            frac = (x - pad) / max(1, width - 2 * pad)
            frac = max(0.0, min(1.0, frac))
            var.set(lo + frac * (hi - lo))
            self._on_slider_change()

        def on_press(event):
            _set_from_x(event.x)
            dragging[0] = True
            return "break"

        def on_motion(event):
            if dragging[0]:
                _set_from_x(event.x)
                return "break"

        def on_release(event):
            dragging[0] = False

        scale.bind("<ButtonPress-1>", on_press)
        scale.bind("<B1-Motion>", on_motion)
        scale.bind("<ButtonRelease-1>", on_release)

    # -- Button bar --

    def _build_button_bar(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X)

        ttk.Button(frame, text=S["apply"], command=self._apply).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(frame, text=S["reset_defaults"], command=self._reset).pack(side=tk.LEFT)

        lang_label = "中文" if _current_lang == "en" else "English"
        ttk.Button(frame, text=lang_label, command=self._toggle_language).pack(side=tk.RIGHT)

    # -- Status bar --

    def _build_status_bar(self, parent):
        bottom = ttk.Frame(parent)
        bottom.pack(fill=tk.X, pady=(10, 0))

        self.status_var = tk.StringVar(value=S["ready"])
        bar = ttk.Label(bottom, textvariable=self.status_var, relief="sunken", anchor="w", padding=(5, 2))
        bar.pack(side=tk.LEFT, fill=tk.X, expand=True)

        about_btn = ttk.Button(bottom, text=" ? ", width=3, command=self._show_about)
        about_btn.pack(side=tk.RIGHT, padx=(5, 0))

    def _show_about(self):
        messagebox.showinfo(S["about_title"], S["about_text"])

    # ---- Helpers -----------------------------------------------------------

    def _get_monitor_value(self):
        """Return 'all' or the monitor index as a string."""
        sel = self.monitor_combo.current()
        if sel <= 0:
            return "all"
        return str(self.displays[sel - 1][0])

    def _set_monitor_from_value(self, monitor):
        """Set the monitor combobox from a stored preset value."""
        if monitor == "all":
            self.monitor_combo.current(0)
            return
        try:
            idx = int(monitor)
            for i, (di, _, _) in enumerate(self.displays):
                if di == idx:
                    self.monitor_combo.current(i + 1)
                    return
        except (ValueError, IndexError):
            pass
        self.monitor_combo.current(0)

    # ---- Slider callbacks --------------------------------------------------

    def _on_slider_change(self):
        self.brightness_val_lbl.config(text=f"{self.brightness_var.get():.0f}%")
        self.contrast_val_lbl.config(text=f"{self.contrast_var.get():.0f}%")
        self.gamma_val_lbl.config(text=f"{self.gamma_var.get():.2f}")

    def _apply(self):
        monitor = self._get_monitor_value()
        gamma = self.gamma_var.get()
        brightness = self.brightness_var.get()
        contrast = self.contrast_var.get()
        results = apply_to_monitors(monitor, self.displays, gamma, brightness, contrast)
        ok = sum(1 for _, s in results if s)
        self.status_var.set(S["status_applied"].format(
            gamma=gamma, brightness=brightness, contrast=contrast,
            ok=ok, total=len(results),
        ))

    def _reset(self):
        self.brightness_var.set(DEFAULT_BRIGHTNESS)
        self.contrast_var.set(DEFAULT_CONTRAST)
        self.gamma_var.set(DEFAULT_GAMMA)
        self._on_slider_change()
        reset_monitors(self.displays)
        self.status_var.set(S["status_reset"])

    # ---- Preset management -------------------------------------------------

    def _refresh_preset_list(self):
        names = [p["name"] for p in self.presets]
        self.preset_combo["values"] = names

    def _on_preset_selected(self, _=None):
        self._load_selected_preset()

    def _load_selected_preset(self):
        name = self.preset_var.get()
        if not name:
            return
        preset = next((p for p in self.presets if p["name"] == name), None)
        if not preset:
            return
        self.gamma_var.set(preset.get("gamma", DEFAULT_GAMMA))
        self.brightness_var.set(preset.get("brightness", DEFAULT_BRIGHTNESS))
        self.contrast_var.set(preset.get("contrast", DEFAULT_CONTRAST))
        hotkey = preset.get("hotkey", "") or S["none_hotkey"]
        self.hotkey_var.set(hotkey)
        self._set_monitor_from_value(preset.get("monitor", "all"))
        self._on_slider_change()
        self.status_var.set(S["status_loaded"].format(name=name))

    def _current_preset_data(self, name):
        hotkey = self.hotkey_var.get()
        none_values = (S["none_hotkey"], STRINGS["en"]["none_hotkey"], STRINGS["zh"]["none_hotkey"])
        return {
            "name": name,
            "hotkey": hotkey if hotkey not in none_values else "",
            "gamma": round(self.gamma_var.get(), 2),
            "brightness": round(self.brightness_var.get(), 1),
            "contrast": round(self.contrast_var.get(), 1),
            "monitor": self._get_monitor_value(),
        }

    def _save_preset(self):
        name = self.preset_var.get()
        if not name:
            self._save_preset_as()
            return
        self._save_preset_with_name(name)

    def _save_preset_as(self):
        name = simpledialog.askstring(
            S["save_preset_title"], S["preset_name_prompt"], parent=self.root,
        )
        if not name or not name.strip():
            return
        name = name.strip()
        self.preset_var.set(name)
        self._save_preset_with_name(name)

    def _save_preset_with_name(self, name):
        data = self._current_preset_data(name)
        idx = next((i for i, p in enumerate(self.presets) if p["name"] == name), None)
        if idx is not None:
            self.presets[idx] = data
        else:
            self.presets.append(data)
        save_presets(self.presets)
        self._refresh_preset_list()
        self._register_all_hotkeys()
        self.status_var.set(S["status_saved"].format(name=name))

    def _delete_preset(self):
        name = self.preset_var.get()
        if not name:
            return
        msg = S["delete_preset_confirm"].format(name=name)
        if not messagebox.askyesno(S["delete_preset_title"], msg):
            return
        self.presets = [p for p in self.presets if p["name"] != name]
        save_presets(self.presets)
        self.preset_var.set("")
        self._refresh_preset_list()
        self._register_all_hotkeys()
        self.status_var.set(S["status_deleted"].format(name=name))

    # ---- Hotkey management -------------------------------------------------

    def _set_hotkey(self):
        # Cancel any already-running capture
        self._capture_cancel.set()
        self._capture_cancel = threading.Event()

        self.set_hotkey_btn.config(text=S["press_keys"])
        self.root.update()

        cancel = self._capture_cancel

        def capture():
            hotkey = capture_hotkey_combo(keyboard, cancel)
            if hotkey is not None:
                self.root.after(0, lambda: self._finish_set_hotkey(hotkey))

        threading.Thread(target=capture, daemon=True).start()

    def _finish_set_hotkey(self, hotkey):
        if hotkey == "esc":
            self.hotkey_var.set(S["none_hotkey"])
        else:
            self.hotkey_var.set(hotkey)
        self.set_hotkey_btn.config(text=S["set_hotkey"])
        self.status_var.set(S["status_hotkey_captured"].format(hotkey=self.hotkey_var.get()))

    def _clear_hotkey(self):
        # Cancel any in-progress capture
        self._capture_cancel.set()
        self._capture_cancel = threading.Event()
        self.hotkey_var.set(S["none_hotkey"])
        self.set_hotkey_btn.config(text=S["set_hotkey"])
        self.status_var.set(S["status_hotkey_cleared"])

    def _register_all_hotkeys(self):
        """Unregister old hotkeys, then register every preset's hotkey."""
        for handle in self.registered_hotkeys.values():
            try:
                keyboard.remove_hotkey(handle)
            except (KeyError, ValueError):
                pass
        self.registered_hotkeys.clear()

        for preset in self.presets:
            hk = preset.get("hotkey", "")
            if not hk or hk in (STRINGS["en"]["none_hotkey"], STRINGS["zh"]["none_hotkey"]):
                continue
            try:
                handle = keyboard.add_hotkey(
                    hk, lambda p=preset: self._on_preset_hotkey(p),
                )
                self.registered_hotkeys[hk] = handle
            except Exception:
                pass   # invalid hotkey string — skip silently

    def _on_preset_hotkey(self, preset):
        """Apply a preset when its hotkey is pressed.

        This runs on the keyboard hook's listener thread.  The callback must
        return quickly — if the WH_KEYBOARD_LL message-pump thread is blocked
        for longer than the system timeout (~300 ms), Windows will silently
        remove the hook and all global hotkeys stop working.  We therefore
        dispatch the real work to the Tk main-loop via ``root.after``.
        """
        self.root.after(0, lambda p=preset: self._apply_preset(p))

    def _apply_preset(self, preset):
        """Apply *preset* settings (called on the Tk main thread)."""
        gamma = preset.get("gamma", DEFAULT_GAMMA)
        brightness = preset.get("brightness", DEFAULT_BRIGHTNESS)
        contrast = preset.get("contrast", DEFAULT_CONTRAST)
        monitor = preset.get("monitor", "all")
        apply_to_monitors(monitor, self.displays, gamma, brightness, contrast)
        self._ui_show_preset(preset)

    def _ui_show_preset(self, preset):
        self.preset_var.set(preset["name"])
        self.gamma_var.set(preset.get("gamma", DEFAULT_GAMMA))
        self.brightness_var.set(preset.get("brightness", DEFAULT_BRIGHTNESS))
        self.contrast_var.set(preset.get("contrast", DEFAULT_CONTRAST))
        self.hotkey_var.set(preset.get("hotkey", "") or S["none_hotkey"])
        self._set_monitor_from_value(preset.get("monitor", "all"))
        self._on_slider_change()
        self.status_var.set(S["status_toggle_on"].format(name=preset["name"]))

    # ---- Language switching -------------------------------------------------

    def _toggle_language(self):
        global S, _current_lang

        # Snapshot current state
        brightness = self.brightness_var.get()
        contrast = self.contrast_var.get()
        gamma = self.gamma_var.get()
        hotkey = self.hotkey_var.get()
        preset_name = self.preset_var.get()
        monitor = self._get_monitor_value()

        # Normalize hotkey so it doesn't get lost across language swap
        none_values = (STRINGS["en"]["none_hotkey"], STRINGS["zh"]["none_hotkey"])
        if hotkey in none_values:
            hotkey = None

        # Swap language
        _current_lang = "zh" if _current_lang == "en" else "en"
        S = STRINGS[_current_lang]

        # Destroy old UI and rebuild
        self.main_frame.destroy()
        self._build_ui()
        self._register_all_hotkeys()

        # Restore state
        self.brightness_var.set(brightness)
        self.contrast_var.set(contrast)
        self.gamma_var.set(gamma)
        self.hotkey_var.set(hotkey if hotkey else S["none_hotkey"])
        self.preset_var.set(preset_name)
        self._set_monitor_from_value(monitor)
        self._on_slider_change()

        self.root.title(S["window_title"])
        self.status_var.set(S["ready"])

    # ---- Shutdown ----------------------------------------------------------

    def _on_close(self):
        reset_monitors(self.displays)
        self.root.destroy()
