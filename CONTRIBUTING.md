# Contributing to ZooT-PC

Thank you for your interest in contributing! This document outlines the process for contributing to ZooT-PC.

## Table of Contents
- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Testing](#testing)
- [Submitting Changes](#submitting-changes)
- [Code Style](#code-style)
- [Architecture Overview](#architecture-overview)

---

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](https://www.contributor-covenant.org/version/2/1/code_of_conduct/). By participating, you agree to uphold this code. Report unacceptable behavior to the maintainers.

---

## Getting Started

1. **Fork** the repository on GitHub
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/ZooT-PC.git
   cd ZooT-PC
   ```
3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/AjncSystem/ZooT-PC.git
   ```

---

## Development Setup

### Prerequisites
- Windows 10/11
- Visual Studio 2022 (Desktop development with C++)
- LLVM/Clang 22.1.8
- CMake 4.0.3+, Ninja 1.12.1+
- Vulkan SDK 1.4.309.0+
- Python 3.12
- Git

### Build the Core (eden-cli)
```cmd
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
set "ROOT=%cd%"
set "R=%ROOT:\=/%"
set "LLVM=C:\Program Files\LLVM\bin"
set "CMAKE=C:\Program Files\CMake\bin\cmake.exe"
set "BUILD=%R%/build"
set "FLAGS=-DWIN32 -D_WINDOWS -DNOMINMAX -flto=thin -fprofile-use=%R%/src/lichii-windows.profdata -Wno-error=profile-instr-out-of-date -Wno-error=profile-instr-unprofiled -Wno-error=backend-plugin"
%CMAKE% -S %R%/src -B %BUILD% -G Ninja ^
  -DCMAKE_BUILD_TYPE=Release ^
  -DBUILD_TESTING=OFF -DYUZU_TESTS=OFF ^
  -DENABLE_QT=OFF -DYUZU_CMD=ON ^
  -DYUZU_ROOM=OFF -DYUZU_ROOM_STANDALONE=OFF ^
  -DYUZU_USE_BUNDLED_SDL3=ON ^
  -DENABLE_UPDATE_CHECKER=OFF -DENABLE_WEB_SERVICE=OFF ^
  -DUSE_DISCORD_PRESENCE=OFF ^
  -DLICHII_BUILD_TAG=zoot-dev -DLICHII_BUILD_PLATFORM=windows-x86_64-zoot ^
  "-DCMAKE_C_COMPILER=%LLVM%/clang-cl.exe" ^
  "-DCMAKE_CXX_COMPILER=%LLVM%/clang-cl.exe" ^
  "-DCMAKE_LINKER=%LLVM%/lld-link.exe" ^
  "-DCMAKE_AR=%LLVM%/llvm-lib.exe" ^
  "-DCMAKE_RC_COMPILER=%LLVM%/llvm-rc.exe" ^
  "-DCMAKE_C_FLAGS=%FLAGS%" ^
  "-DCMAKE_CXX_FLAGS=-EHsc %FLAGS%"
cmake --build %BUILD% --target yuzu-cmd --parallel 20
```

### Build the Launcher
```powershell
pip install PyInstaller==6.11.0 pillow==11.0.0
pyinstaller --noconfirm --clean --onedir --contents-directory launcher --windowed --name ZooT `
  --icon zoot/launcher/assets/zoot.ico `
  --add-data "zoot/launcher/assets;assets" `
  --paths zoot/launcher `
  zoot/launcher/zoot_launcher.py
```

### Run Tests
```bash
# Python linting (runs in CI)
pip install flake8==7.1.1 black==24.10.0 isort==5.13.2 mypy==1.14.1 codespell==2.3.0 shellcheck-py==0.10.0.1
flake8 zoot/launcher --max-line-length=120 --ignore=E402,W503
black --check --line-length=120 zoot/launcher
isort --check-only --profile=black zoot/launcher
mypy --ignore-missing-imports zoot/launcher
codespell --skip="*.profdata,*.bin,*.zip,*.png,*.jpg,*.ico,*.ttf,*.dll,*.pyd,*.so,*.exe" --ignore-words=.codespellrc .
```

---

## Making Changes

### Branch Naming
- `feature/<short-description>` — New features
- `fix/<short-description>` — Bug fixes
- `docs/<short-description>` — Documentation only
- `refactor/<short-description>` — Code refactoring
- `ci/<short-description>` — CI/CD changes

### Commit Messages
Follow [Conventional Commits](https://www.conventionalcommits.org/):
```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`, `ci`, `build`

Examples:
```
feat(launcher): add dark/light theme switching
fix(core): resolve shader compilation crash on AMD GPUs
docs: update README with FSR 4 requirements
ci: add code signing job to workflow
```

### Pull Request Process
1. Create a feature branch from `main`
2. Make your changes with clear, focused commits
3. Run linting and tests locally
4. Push to your fork and open a PR against `main`
5. Ensure CI passes (lint, build-windows, build-launcher, package, security)
6. Request review from maintainers
7. Address review feedback
8. PR will be squash-merged after approval

---

## Testing

### Manual Testing Checklist
Before submitting a PR, verify:
- [ ] Launcher starts without errors
- [ ] Game detection works (auto-scan + manual browse)
- [ ] Settings persist across restarts
- [ ] Theme switching (dark/light) works
- [ ] Language switching works (PT, EN, ES, FR, JA, KO, RU)
- [ ] Shader precompilation completes
- [ ] Upscalers work (Built-in, FSR 3.1, FSR 4, DLSS if hardware available)
- [ ] Frame generation toggles
- [ ] Input: keyboard+mouse and controller simultaneously
- [ ] In-game shortcuts (F1, F7, F8, F10, F11)
- [ ] Art caching works (covers, icons)
- [ ] Logs are written in JSON format
- [ ] Portable package assembles correctly
- [ ] NSIS installer builds and installs correctly

### CI Pipeline
The GitHub Actions workflow (`.github/workflows/ci.yml`) runs:
1. **lint** — Python (flake8, black, isort, mypy, codespell), shell (shellcheck), C++ (clang-format)
2. **build-windows** — Core build (clang-cl + ThinLTO + PGO)
3. **build-launcher** — PyInstaller --onedir build
4. **package** — Assemble portable ZIP
5. **sign-package** — Code signing (if secrets configured)
6. **build-installer** — NSIS installer
7. **release** — GitHub Release on tag push
8. **security** — Trivy vulnerability scan

---

## Code Style

### Python (Launcher)
- **Line length**: 120 chars
- **Formatter**: `black --line-length=120`
- **Imports**: `isort --profile=black`
- **Linting**: `flake8 --max-line-length=120 --ignore=E203,E402,W503,W504`
- **Type hints**: Encouraged, checked with `mypy --ignore-missing-imports`
- **Naming**: `snake_case` for functions/variables, `PascalCase` for classes, `UPPER_SNAKE_CASE` for constants

### C++ (Core)
- **Formatter**: `clang-format` (style defined in `.clang-format`)
- **Standard**: C++20
- **Naming**: `snake_case` for functions/variables, `PascalCase` for classes/types, `kConstantCase` for constants
- **Headers**: Include guards (`#pragma once` preferred)

### Shell / PowerShell
- **Linting**: `shellcheck -x`
- **PowerShell**: Use approved verbs, `PascalCase` for functions, `snake_case` for variables

---

## Architecture Overview

### High-Level
```
┌─────────────────────────────────────────────────────────────┐
│                      ZooT.exe (Launcher)                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────────┐  │
│  │  Theme   │ │  i18n    │ │ Validate │ │   ArtCache     │  │
│  │ (dark/lt)│ │ (7 langs)│ │ (SHA256) │ │ (LRU, 200MB)   │  │
│  └──────────┘ └──────────┘ └──────────┘ └────────────────┘  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────────┐  │
│  │ Logging  │ │  Update  │ │ Controls │ │    Pages       │  │
│  │ (JSON)   │ │(GitHub)  │ │(input)   │ │(UI navigation) │  │
│  └──────────┘ └──────────┘ └──────────┘ └────────────────┘  │
└──────────────────────────┬────────────────────────────────────┘
                           │ subprocess.Popen
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    eden-cli.exe (Core)                       │
│  Lichii (yuzu fork) — clang-cl + ThinLTO + PGO              │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────────┐  │
│  │  GPU     │ │  Audio   │ │  Input   │ │   Upscalers    │  │
│  │ (Vulkan) │ │ (SDL3)   │ │ (SDL3)   │ │ (FSR/DLSS/FG)  │  │
│  └──────────┘ └──────────┘ └──────────┘ └────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Key Launcher Modules (`zoot/launcher/`)
| Module | Purpose |
|--------|---------|
| `zoot_launcher.py` | Main app, pages, settings, game detection, update check |
| `zoot_theme.py` | Dark/light theme, dynamic switching, color system |
| `zoot_i18n.py` | Internationalization (7 languages) |
| `zoot_validate.py` | Game file validation (SHA-256, known hashes) |
| `zoot_artcache.py` | Cover/icon caching (LRU, 200MB, background preload) |
| `zoot_logging.py` | Structured JSON logging, rotation, custom levels |
| `zoot_update.py` | GitHub Releases auto-updater (robocopy + Wait-Process) |
| `zoot_controls.py` | Input bindings, controller/kbm, eden-cli integration |

### Configuration Files
| File | Purpose |
|------|---------|
| `.github/workflows/ci.yml` | Full CI/CD pipeline |
| `signing.yml` | Code signing configuration |
| `sign_package.ps1` | Local signing script |
| `zoot/installer.nsi` | NSIS installer script |
| `zoot/build_installer.ps1` | Installer build script |

---

## Reporting Issues

Use the [GitHub Issues](https://github.com/AjncSystem/ZooT-PC/issues) tracker. Please include:
- ZooT-PC version (from launcher title bar)
- Windows version (`winver`)
- GPU model and driver version
- Steps to reproduce
- Relevant log excerpts (`user/zoot/launcher.log`, `user/log/eden_log.txt`)

---

## License

By contributing, you agree that your contributions will be licensed under **GPL-3.0-or-later**, the same license as the project.