"""Hotkey capture utilities."""

import threading


# Scan codes for numpad number keys (Windows).
# keyboard.read_hotkey() maps these to regular "6" etc. when numlock is on,
# so we detect them by scan code instead.
NUMPAD_SCANCODES = {
    71: "num 7",
    72: "num 8",
    73: "num 9",
    75: "num 4",
    76: "num 5",
    77: "num 6",
    79: "num 1",
    80: "num 2",
    81: "num 3",
    82: "num 0",
    83: "num decimal",
}


def capture_hotkey_combo(keyboard_module, cancel_event: threading.Event) -> str | None:
    """Capture a hotkey combo using a keyboard hook.

    Returns the hotkey string, ``'esc'`` for Escape, or ``None`` if cancelled.
    """
    modifiers: list[str] = []
    main_key = [None]
    held: set[int] = set()
    done = threading.Event()

    def on_key(event):
        name = event.name
        scan = event.scan_code

        if event.event_type == keyboard_module.KEY_DOWN:
            held.add(scan)

            if name == "esc" and not modifiers and main_key[0] is None:
                main_key[0] = "esc"
                done.set()
                return

            if name in ("ctrl", "left ctrl", "right ctrl"):
                if "ctrl" not in modifiers:
                    modifiers.append("ctrl")
                return
            if name in ("alt", "left alt", "right alt"):
                if "alt" not in modifiers:
                    modifiers.append("alt")
                return
            if name in ("shift", "left shift", "right shift"):
                if "shift" not in modifiers:
                    modifiers.append("shift")
                return

            main_key[0] = NUMPAD_SCANCODES.get(scan, name)

        elif event.event_type == keyboard_module.KEY_UP:
            held.discard(scan)
            if not held and main_key[0] is not None:
                done.set()

    hook = keyboard_module.hook(on_key, suppress=True)

    while not done.is_set() and not cancel_event.is_set():
        done.wait(timeout=0.1)

    keyboard_module.unhook(hook)

    if cancel_event.is_set() or main_key[0] is None:
        return None
    if main_key[0] == "esc":
        return "esc"
    return "+".join(modifiers + [main_key[0]])
