# Changelog

All notable changes to ZooT-PC are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added
- Comprehensive CI/CD pipeline (`.github/workflows/ci.yml`) with:
  - Linting (Python, Shell, C++)
  - Windows build (clang-cl + ThinLTO + PGO)
  - Launcher build (PyInstaller --onedir)
  - Portable package assembly
  - Optional code signing (with GitHub secrets)
  - NSIS installer build
  - GitHub Release automation
  - Security scanning (Trivy)
- NSIS installer (`zoot/installer.nsi`, `zoot/build_installer.ps1`) with:
  - Component selection (Core, Launcher, Docs, Licenses, Streamline)
  - Start Menu + Desktop shortcuts
  - Uninstaller preserving user data
  - License agreement (GPL-3.0)
- Code signing infrastructure:
  - `signing.yml` — Configuration documentation
  - `sign_package.ps1` — Local signing script (cert store or .pfx)
  - CI job for automated signing on tag push

### Changed
- **Launcher theme system completely rewritten** (`zoot_theme.py`):
  - Dark/Light mode support with dynamic switching
  - System theme detection (Windows 10/11)
  - Theme persists across restarts
  - Switchable from Language page in launcher
- **Game file validation** (`zoot_validate.py`):
  - SHA-256 checksum verification
  - File size checks
  - Known hashes database for common dumps
  - Validates .nup, .nx, .nsp, .xci formats
- **Art caching** (`zoot_artcache.py`):
  - LRU cleanup with 200 MB size limit
  - 90-day max age for cache entries
  - Background preloading of covers/icons/shield
  - Separate directories for covers, icons, screenshots
- **Structured logging** (`zoot_logging.py`):
  - JSON Lines format with rotation (5 MB, 3 backups)
  - Custom log levels: LAUNCHER_EVENT (25), GAME_EVENT (26), CACHE_OP (27), VALIDATION (28)
  - Structured fields for all event types
  - UTF-8 encoding, ISO-8601 timestamps

### Fixed
- Launcher now properly handles missing/corrupted game files
- Theme switching no longer requires restart
- Art cache cleanup runs automatically on startup
- Log rotation prevents unbounded growth

---

## [1.01] - 2025-XX-XX

### Added
- Initial public release
- Portable ZIP distribution
- Launcher with game detection, settings, shader precompilation
- Core emulator (eden-cli) built with clang-cl + ThinLTO + PGO
- Upscaling: Built-in, AMD FSR 3.1, AMD FSR 4, NVIDIA DLSS
- Frame generation 2×
- Keyboard/mouse + controller simultaneous input
- In-game shortcuts (F1, F7, F8, F10, F11)
- Internationalization (PT, EN, ES, FR, JA, KO, RU)
- Auto-updater via GitHub Releases
- Custom cover art (`user/zoot/capa.png`) and icon (`user/zoot/icon.png`)

### Features
- Shader precompilation (GPL method) — minimal stutter
- Resolution, scaling filter, anti-aliasing, aspect ratio
- Fullscreen, VSync, TV/handheld mode
- Anisotropic filtering up to 16×
- Audio: stereo/5.1/mono, device selection, mute on unfocus
- Fully remappable controls
- Performance overlay (FPS, frame time, VRAM, RAM)
- Save management, log viewing

---

## Versioning Scheme

- **Major** (X.0.0): Breaking changes, major architecture shifts
- **Minor** (X.Y.0): New features, significant improvements
- **Patch** (X.Y.Z): Bug fixes, small improvements
- **Build metadata**: `X.Y.Z.N` where N = GitHub Actions run number (CI builds)

---

## Release Types

| Type | Tag Format | Artifacts |
|------|------------|-----------|
| Stable | `vX.Y.Z` | Portable ZIP (signed if cert available), NSIS Installer |
| Pre-release | `vX.Y.Z-rc.N` | Portable ZIP, NSIS Installer |
| Development | `vX.Y.Z-dev.N` | Portable ZIP only |

---

## Upgrade Notes

### From 1.00 to 1.01+
- **Portable**: Extract new ZIP over old (preserves `user/` folder)
- **Installer**: Run new installer (preserves `user/` folder)
- **Settings**: All settings migrate automatically
- **Cache**: Art cache rebuilt on first launch (improved structure)
- **Logs**: New JSON format — old text logs in `user/zoot/launcher.log` can be deleted

---

## Links

- [Releases](https://github.com/AjncSystem/ZooT-PC/releases)
- [Issues](https://github.com/AjncSystem/ZooT-PC/issues)
- [Discussions](https://github.com/AjncSystem/ZooT-PC/discussions)
- [CI/CD Pipeline](https://github.com/AjncSystem/ZooT-PC/actions/workflows/ci.yml)