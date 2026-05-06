# Gamma Tool

A lightweight Windows GUI for adjusting display **gamma**, **brightness**, and **contrast** via sliders, with saveable presets and system-wide hotkeys.

> **Platform:** Windows only.

---

## Requirements

- Windows 10 / 11
- Python 3.10 or newer
- Administrator privileges (required for global hotkeys and gamma control)

---

## Install

```bash
# 1. Clone the repository
git clone https://github.com/your-username/gamma-hotkey.git
cd gamma-hotkey

# 2. Create a virtual environment
python -m venv .venv

# 3. Activate it
.venv\Scripts\activate        # Windows CMD / PowerShell

# 4. Install dependencies
pip install keyboard
```

---

## Run

```bash
# From the project root, with the venv active:
python main.py
```

The app will prompt for administrator privileges automatically on first launch if it is not already elevated.

---

## Build

```bat
build_exe.bat
```

Produces `dist\gamma-tool.exe` — a standalone executable that requires no Python installation.

---

## Usage

| Action | How |
|--------|-----|
| Adjust display | Move the Brightness, Contrast, or Gamma sliders then click **Apply** |
| Save a preset | Set the sliders, type a name, click **Save As…** |
| Assign a hotkey | Select a preset, click **Set Hotkey**, press the desired key combo |
| Trigger a preset | Press the assigned hotkey anywhere — no window needed |
| Reset | Click **Reset to Defaults** to restore gamma=1.0, brightness=50%, contrast=50% |
| Switch language | Click the **中文 / English** button in the bottom-right corner |

Presets are stored in `presets.json` next to the executable (or script).

---

---

# Gamma Tool（中文说明）

一款轻量级 Windows 显示调节工具，支持通过滑块调整**伽马**、**亮度**和**对比度**，可保存预设并绑定全局热键。

> **平台限制：** 仅支持 Windows。

---

## 系统要求

- Windows 10 / 11
- Python 3.10 及以上
- 管理员权限（全局热键和伽马控制所需）

---

## 安装

```bash
# 1. 克隆仓库
git clone https://github.com/your-username/gamma-hotkey.git
cd gamma-hotkey

# 2. 创建虚拟环境
python -m venv .venv

# 3. 激活虚拟环境
.venv\Scripts\activate        # Windows CMD / PowerShell

# 4. 安装依赖
pip install keyboard
```

---

## 运行

```bash
# 在项目根目录，激活虚拟环境后执行：
python main.py
```

首次启动时若权限不足，程序会自动申请管理员权限。

---

## 打包构建

```bat
build_exe.bat
```

输出 `dist\gamma-tool.exe`，无需安装 Python 即可运行。

---

## 使用说明

| 操作 | 方式 |
|------|------|
| 调节显示效果 | 拖动亮度、对比度或伽马滑块，点击**应用** |
| 保存预设 | 调好参数后输入名称，点击**另存为…** |
| 绑定热键 | 选中预设，点击**设置热键**，按下目标组合键 |
| 触发预设 | 在任意界面按下已绑定的热键，无需打开窗口 |
| 恢复默认 | 点击**恢复默认**，还原为伽马=1.0、亮度=50%、对比度=50% |
| 切换语言 | 点击右下角的 **中文 / English** 按钮 |

预设保存在可执行文件（或脚本）同目录下的 `presets.json` 文件中。
