# Changelog

This project follows [Semantic Versioning](https://semver.org/).

## [1.2.0] - 2026-12-27

### Changed
- All in-game text, toasts, HUD, help overlay and CLI help are now in English
- Mode labels are now `Pixel` / `Woodcut` / `Wire`; ornaments now have English names
- README is now bilingual (English + 简体中文) with a gameplay screenshot; CONTRIBUTING and Makefile help translated to English

## [1.1.0] - 2026-12-27

### Added
- `--version` CLI flag
- Zero-dependency unittest suite `tests/test_cedar.py` (CLI, snapshot frames, canvas, game logic, install script, repo consistency)
- `Makefile`: `build` / `test` / `check` / `snapshot` / `install` / `uninstall` / `clean`
- GitHub Actions CI (Python 3.10 / 3.11 / 3.12 / 3.13)
- `LICENSE` (MIT), `CONTRIBUTING.md`, `.gitignore`

### Improved
- `install.sh` now checks for Python >= 3.10
- `README.md` documents the version flag, development, testing and contribution workflow
- Standardized repository layout and initialized Git history

## [1.0.0] - 2026-11-01

### Initial release
- Single-file, zero-dependency terminal pixel winter night game and screensaver: `NO.25 · Cedar`
- TrueColor half-block rendering, four-phase snow fox intro, keyboard + SGR mouse interactions
- Ink / paper day–night themes, three texture modes, screensaver and idle auto-screensaver
- One-step install script `install.sh`
