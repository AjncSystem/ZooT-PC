# ZooT-PC

[![GitHub Release](https://img.shields.io/github/v/release/AjncSystem/ZooT-PC?include_prereleases&sort=semver)](https://github.com/AjncSystem/ZooT-PC/releases)
[![GitHub Actions Workflow Status](https://img.shields.io/github/actions/workflow/status/AjncSystem/ZooT-PC/ci.yml?branch=main)](https://github.com/AjncSystem/ZooT-PC/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/License-GPL--3.0-or--later-blue.svg)](https://www.gnu.org/licenses/gpl-3.0.html)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows%2010%2F11-lightgrey.svg)]()

**ZooT-PC** is a portable PC port of *The Legend of Zelda: Ocarina of Time* (Nintendo Switch 2 version), built on top of [Lichii](https://github.com/zortos293/Lichii) (GPL-3.0).

> **Important:** This package does **not** include the game, keys, firmware, or any Nintendo assets. You must provide your own legally obtained game dump (`.nup`, `.nx`, `.nsp`, or `.xci`).

---

## Quick Start

1. **Download** the latest `ZooT-PC-vX.XX.zip` from [Releases](https://github.com/AjncSystem/ZooT-PC/releases) (or run the NSIS installer `ZooT-PC-Setup-vX.XX.exe`).
2. **Extract** anywhere — it's fully portable, all data stays inside the folder under `user/`.
3. **Run** `ZooT.exe`. On first launch it will scan your drives for the game; pick your dump file or use "Browse...".
4. **Press PLAY**. On first run (and after GPU driver updates) shaders are compiled — a one-time process taking a few minutes. Press `Esc` to skip.

> **SmartScreen warning (red screen)?** ZooT.exe and eden-cli.exe are unsigned. Click "More info" → "Run anyway" (only the first time). Source code is public at [github.com/AjncSystem/ZooT-PC](https://github.com/AjncSystem/ZooT-PC).

---

## Features

### Graphics
- **Shader Precompilation (GPL method)** — Shaders built in parts, linked on-demand for minimal stutter
- **Upscaling** — Built-in, **AMD FSR 3.1** (any GPU), **AMD FSR 4** (AMD GPUs), **NVIDIA DLSS** (RTX GPUs; official DLLs in `streamline/`)
- **Frame Generation 2×** — Inserts a generated frame between two game frames
- **Anisotropic Filtering** — Up to 16× (default)
- **Resolution, scaling filter (FSR 1), anti-aliasing, aspect ratio, fullscreen, VSync, TV/handheld mode**
- **Video memory usage control, DLSS model selection**

### Audio
- Stereo, 5.1 surround, or mono
- Audio device selection
- Mute when unfocused (Game → Audio)

### Input
- **Keyboard + mouse AND controller work simultaneously, always**
- Default: WASD move (C = walk), mouse = camera (click game window to lock; Esc/F1 to release), LMB = sword (B), RMB = aim (ZL), Space = action (A)
- Fully remappable in Launcher → Controls

### In-Game Shortcuts
| Key | Action |
|-----|--------|
| `F1` | ZooT menu (tabs with Q/E, mouse works) |
| `F7` | FPS mode (60 / 30 / unlimited) |
| `F8` | Toggle frame generation |
| `F10` | Performance overlay (FPS, frame time, VRAM, RAM) |
| `F11` | Toggle fullscreen |

### Launcher Features
- **Dark/Light theme** with dynamic switching
- **Game file validation** (SHA-256 checksums, known hashes database)
- **Art caching** for covers/icons (LRU cleanup, 200 MB limit, background preloading)
- **Structured JSON logging** with rotation (launcher events, game events, cache operations)
- **Auto-updater** via GitHub Releases (robocopy + Wait-Process for atomic updates)
- **Internationalization** — PT, EN, ES, FR, JA, KO, RU

---

## Customization (per-user, inside `user/`)

| File | Purpose |
|------|---------|
| `user/zoot/capa.png` (or `.jpg`) | Game cover art in launcher |
| `user/zoot/icon.png` | Game window icon |

---

## Folder Structure

```
ZooT-PC/
├── ZooT.exe              # Launcher (PyInstaller --onedir)
├── eden-cli.exe          # Core emulator (clang-cl + ThinLTO + PGO)
├── launcher/             # Launcher Python modules & assets
├── streamline/           # NVIDIA Streamline DLLs (DLSS) — optional
├── licenses/             # All license files
├── user/                 # All user data (portable!)
│   ├── nand/user/save    # Save files (Launcher → Saves)
│   ├── log/eden_log.txt  # Game log (Launcher → Log)
│   └── zoot/launcher.log # Launcher errors
└── README-ZooT.txt       # Legacy text readme
```

---

## Building from Source

### Prerequisites
- Windows 10/11 with Visual Studio 2022 (Desktop development with C++)
- LLVM/Clang 22.1.8 (`clang-cl`, `lld-link`, `llvm-lib`, `llvm-rc`)
- CMake 4.0.3+, Ninja 1.12.1+
- Vulkan SDK 1.4.309.0+
- Python 3.12 (for launcher build)
- NSIS 3.09 (for installer, optional)

### Build Steps
```powershell
# 1. Build eden-cli (clang-cl + ThinLTO + PGO)
# Matches local build.bat exactly — see .github/workflows/ci.yml for details

# 2. Build launcher (PyInstaller --onedir)
pyinstaller --noconfirm --clean --onedir --contents-directory launcher `
  --windowed --name ZooT --icon zoot/launcher/assets/zoot.ico `
  --add-data "zoot/launcher/assets;assets" `
  --paths zoot/launcher `
  zoot/launcher/zoot_launcher.py

# 3. Assemble portable package
# See package job in .github/workflows/ci.yml

# 4. (Optional) Build NSIS installer
.\zoot\build_installer.ps1 -Version "1.01.0"
```

### Code Signing (Optional)
See [signing.yml](signing.yml) and [sign_package.ps1](sign_package.ps1) for local signing setup. CI signing requires GitHub secrets:
- `SIGNING_CERTIFICATE_BASE64` — Base64-encoded `.pfx`
- `SIGNING_CERTIFICATE_PASSWORD` — PFX password
- `SIGNING_TIMESTAMP_SERVER` — (optional) Custom RFC 3161 timestamp server

---

## License

ZooT-PC is licensed under **GPL-3.0-or-later**. See [LICENSE.txt](src/LICENSE.txt) and `licenses/`.

- Core emulator: [Lichii](https://github.com/zortos293/Lichii) (GPL-3.0)
- Launcher: Original code (GPL-3.0-or-later)
- NVIDIA Streamline: [NVIDIA License](licenses/nvidia-streamline/)
- Fonts: Cinzel (OFL), Inter (OFL)
- Third-party licenses in `licenses/third-party/`

---

## Disclaimer

This project is **not affiliated with, endorsed by, or sponsored by Nintendo**. *The Legend of Zelda: Ocarina of Time* is a trademark of Nintendo. This port is for educational and preservation purposes only. Use your own legally obtained game dumps.