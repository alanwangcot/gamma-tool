"""Windows display API wrappers for gamma/brightness/contrast control."""

import ctypes
from ctypes import wintypes
import winreg

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

DISPLAY_DEVICE_ACTIVE = 0x00000001


class DISPLAY_DEVICE(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("DeviceName", ctypes.c_wchar * 32),
        ("DeviceString", ctypes.c_wchar * 128),
        ("StateFlags", wintypes.DWORD),
        ("DeviceID", ctypes.c_wchar * 128),
        ("DeviceKey", ctypes.c_wchar * 128),
    ]


GammaRamp = ctypes.c_ushort * 256 * 3

# Nvidia Control Panel defaults
DEFAULT_BRIGHTNESS = 50.0
DEFAULT_CONTRAST = 50.0
DEFAULT_GAMMA = 1.0

# Slider ranges (match Nvidia Control Panel)
BRIGHTNESS_MIN, BRIGHTNESS_MAX = 0.0, 100.0
CONTRAST_MIN, CONTRAST_MAX = 0.0, 100.0
GAMMA_MIN, GAMMA_MAX = 0.40, 2.80


def _parse_edid_name(edid):
    """Extract the monitor model name from raw EDID bytes."""
    if not edid or len(edid) < 128:
        return None
    for offset in (54, 72, 90, 108):
        # Descriptor tag 0xFC = monitor name
        if edid[offset] == 0 and edid[offset + 1] == 0 and edid[offset + 3] == 0xFC:
            name = bytes(edid[offset + 5 : offset + 18])
            return name.decode("ascii", errors="ignore").strip("\n").strip()
    return None


def _get_edid_monitor_names():
    """Read monitor names from EDID data in the Windows registry."""
    names = {}
    base = r"SYSTEM\CurrentControlSet\Enum\DISPLAY"
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base) as disp_key:
            i = 0
            while True:
                try:
                    hw_id = winreg.EnumKey(disp_key, i)
                except OSError:
                    break
                i += 1
                if hw_id in names:
                    continue
                try:
                    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, f"{base}\\{hw_id}") as hw_key:
                        j = 0
                        while True:
                            try:
                                inst = winreg.EnumKey(hw_key, j)
                            except OSError:
                                break
                            j += 1
                            try:
                                path = f"{base}\\{hw_id}\\{inst}\\Device Parameters"
                                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as params:
                                    edid, _ = winreg.QueryValueEx(params, "EDID")
                                    name = _parse_edid_name(edid)
                                    if name:
                                        names[hw_id] = name
                                        break
                            except OSError:
                                pass
                except OSError:
                    pass
    except OSError:
        pass
    return names


def get_displays():
    """Return list of (index, device_name, description) for active displays."""
    edid_names = _get_edid_monitor_names()
    displays = []
    adapter = DISPLAY_DEVICE()
    adapter.cb = ctypes.sizeof(DISPLAY_DEVICE)
    monitor_dev = DISPLAY_DEVICE()
    monitor_dev.cb = ctypes.sizeof(DISPLAY_DEVICE)
    i = 0
    while user32.EnumDisplayDevicesW(None, i, ctypes.byref(adapter), 0):
        if adapter.StateFlags & DISPLAY_DEVICE_ACTIVE:
            desc = adapter.DeviceString.strip()
            if user32.EnumDisplayDevicesW(adapter.DeviceName, 0, ctypes.byref(monitor_dev), 0):
                parts = monitor_dev.DeviceID.strip().split("\\")
                if len(parts) >= 2 and parts[1] in edid_names:
                    desc = edid_names[parts[1]]
                else:
                    desc = monitor_dev.DeviceString.strip()
            displays.append((len(displays) + 1, adapter.DeviceName.strip(), desc))
        i += 1
    return displays


def build_gamma_ramp(gamma, brightness, contrast):
    """Build a 256x3 gamma ramp combining gamma, brightness, and contrast."""
    contrast_factor = contrast / 50.0
    brightness_offset = (brightness - 50.0) / 100.0
    ramp = GammaRamp()
    for i in range(256):
        g = (i / 255.0) ** (1.0 / gamma)
        value = (g - 0.5) * contrast_factor + 0.5 + brightness_offset
        value = max(0.0, min(1.0, value))
        output = min(65535, max(0, int(value * 65535 + 0.5)))
        ramp[0][i] = ramp[1][i] = ramp[2][i] = output
    return ramp


def set_display(device_name, gamma, brightness, contrast):
    """Set gamma, brightness, and contrast for a specific display."""
    dc = gdi32.CreateDCW(device_name, None, None, None)
    if not dc:
        return False
    ramp = build_gamma_ramp(gamma, brightness, contrast)
    result = gdi32.SetDeviceGammaRamp(dc, ctypes.byref(ramp))
    gdi32.DeleteDC(dc)
    return bool(result)


def apply_to_monitors(monitor, displays, gamma, brightness, contrast):
    """Apply settings to the specified monitor(s). Returns list of (desc, ok)."""
    if monitor == "all":
        targets = [(name, desc) for _, name, desc in displays]
    else:
        idx = int(monitor)
        targets = [(name, desc) for i, name, desc in displays if i == idx]
    results = []
    for device_name, desc in targets:
        ok = set_display(device_name, gamma, brightness, contrast)
        results.append((desc, ok))
    return results


def reset_monitors(displays):
    """Reset all monitors to Nvidia defaults."""
    for _, name, _ in displays:
        set_display(name, DEFAULT_GAMMA, DEFAULT_BRIGHTNESS, DEFAULT_CONTRAST)
