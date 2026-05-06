"""Localization resources and language detection for gamma-hotkey."""

import ctypes


STRINGS = {
    "en": {
        "window_title": "Gamma Tool",
        "presets": "Presets",
        "display_settings": "Display Settings",
        "preset": "Preset:",
        "hotkey": "Hotkey:",
        "monitor": "Monitor:",
        "brightness": "Brightness",
        "contrast": "Contrast",
        "gamma": "Gamma",
        "save": "Save",
        "save_as": "Save As…",
        "delete": "Delete",
        "set_hotkey": "Set Hotkey",
        "clear": "Clear",
        "apply": "Apply",
        "reset_defaults": "Reset to Defaults",
        "none_hotkey": "(none)",
        "press_keys": "Press keys…",
        "all_monitors": "All monitors",
        "ready": "Ready",
        "error": "Error",
        "no_displays": "No active displays found.",
        "save_preset_title": "Save Preset",
        "preset_name_prompt": "Preset name:",
        "delete_preset_title": "Delete Preset",
        "delete_preset_confirm": 'Delete preset "{name}"?',
        "status_loaded": "Loaded preset: {name}",
        "status_saved": "Saved preset: {name}",
        "status_deleted": "Deleted preset: {name}",
        "status_hotkey_captured": "Hotkey captured: {hotkey}  (save preset to keep)",
        "status_hotkey_cleared": "Hotkey cleared  (save preset to keep)",
        "status_applied": (
            "Applied: gamma={gamma:.2f}  brightness={brightness:.0f}%  "
            "contrast={contrast:.0f}%  ({ok}/{total} monitors)"
        ),
        "status_reset": "Reset to defaults (gamma=1.00, brightness=50%, contrast=50%)",
        "status_toggle_on": "Hotkey applied — preset: {name}",
        "about_title": "About Gamma Tool",
        "about_text": (
            "Gamma Tool is an independent recreation of "
            '"Gamma Panel" by Tomasz Porosinski.\n\n'
        ),
        "tip_brightness": (
            "Controls how bright or dark your screen looks overall.\n"
            "Think of it like a dimmer switch for your monitor.\n\n"
            "50% = normal.\n"
            "Lower = everything gets darker.\n"
            "Higher = everything gets brighter / washed out."
        ),
        "tip_contrast": (
            "Controls the difference between the lightest and darkest parts of the image.\n\n"
            'Higher contrast = darker blacks and brighter whites — things "pop" more.\n'
            "Lower contrast = everything looks flat and grayish.\n\n"
            "50% = normal."
        ),
        "tip_gamma": (
            "Adjusts the mid-tones — the shades of gray between pure black and pure white.\n\n"
            "Higher gamma = mid-tones get brighter, so shadows and dark areas are easier to see.\n"
            "Great for dark games or movies.\n\n"
            "Lower gamma = mid-tones get darker, image looks heavier and more contrasty.\n\n"
            "1.00 = normal."
        ),
    },
    "zh": {
        "window_title": "Gamma Tool",
        "presets": "预设",
        "display_settings": "显示设置",
        "preset": "预设：",
        "hotkey": "热键：",
        "monitor": "显示器：",
        "brightness": "亮度",
        "contrast": "对比度",
        "gamma": "伽马",
        "save": "保存",
        "save_as": "另存为…",
        "delete": "删除",
        "set_hotkey": "设置热键",
        "clear": "清除",
        "apply": "应用",
        "reset_defaults": "恢复默认",
        "none_hotkey": "（无）",
        "press_keys": "请按键…",
        "all_monitors": "所有显示器",
        "ready": "就绪",
        "error": "错误",
        "no_displays": "未找到活动的显示器。",
        "save_preset_title": "保存预设",
        "preset_name_prompt": "预设名称：",
        "delete_preset_title": "删除预设",
        "delete_preset_confirm": "确定删除预设「{name}」？",
        "status_loaded": "已加载预设：{name}",
        "status_saved": "已保存预设：{name}",
        "status_deleted": "已删除预设：{name}",
        "status_hotkey_captured": "已捕获热键：{hotkey}（保存预设以保留）",
        "status_hotkey_cleared": "热键已清除（保存预设以保留）",
        "status_applied": (
            "已应用：伽马={gamma:.2f}  亮度={brightness:.0f}%  "
            "对比度={contrast:.0f}%（{ok}/{total} 个显示器）"
        ),
        "status_reset": "已恢复默认（伽马=1.00，亮度=50%，对比度=50%）",
        "status_toggle_on": "已应用预设：{name}",
        "about_title": "关于 Gamma Tool",
        "about_text": (
            "Gamma Tool 是对 Tomasz Porosinski 制作的"
            "「Gamma Panel」的独立重制版"
        ),
        "tip_brightness": (
            "控制屏幕整体的明暗程度。\n"
            "就像一个调光开关。\n\n"
            "50% = 正常。\n"
            "越低 = 画面越暗。\n"
            "越高 = 画面越亮，会发白。"
        ),
        "tip_contrast": (
            "控制画面中最亮和最暗部分之间的差异。\n\n"
            "对比度越高 = 黑色更黑，白色更白，画面更鲜明。\n"
            "对比度越低 = 画面看起来灰蒙蒙的。\n\n"
            "50% = 正常。"
        ),
        "tip_gamma": (
            "调节中间色调 —— 纯黑和纯白之间的灰度。\n\n"
            "伽马值越高 = 中间色调变亮，暗处细节更容易看清。\n"
            "适合玩暗色调的游戏或看电影。\n\n"
            "伽马值越低 = 中间色调变暗，画面看起来更沉重。\n\n"
            "1.00 = 正常。"
        ),
    },
}


def detect_language():
    """Return 'zh' if the Windows UI language is Chinese, else 'en'."""
    try:
        langid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        if langid & 0x3FF == 0x04:  # LANG_CHINESE
            return "zh"
    except Exception:
        pass
    return "en"
