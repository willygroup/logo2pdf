# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog][keep-a-changelog],
and this project adheres to [Semantic Versioning][semver].

## [Unreleased]

## - 2026-12-29

### Added
- `src/logo2pdf/` package layout with centralized `pyproject.toml` (`hatchling` backend) and `logo2pdf` / `logo2pdf-gui` entry points.
- Centralized `Paths` helper in `logo2pdf.paths` using `pathlib.Path` with `sys._MEIPASS` PyInstaller support.
- Versioned runtime configuration file `files/config.json` with `argparse` CLI overrides (`--headless`, `--logo`, positional file list) and structured logging.
- Local `.pre-commit-config.yaml` hooks, `pyright` configuration, `logo2pdf.ifp`, and GitHub Actions CI workflow (`.github/workflows/ci.yml`) running Ruff, Pylint (`10.00/10`), Pyright (`basic`), and `unittest`.
- Expanded unit test suite (35 tests) under `tests/*_test.py` with full type annotations, covering `utils` environment helpers and headless CLI execution.

### Changed
- Migrated PDF manipulation from `PyPDF2` to `pypdf` (`>= 7.0.0` compatible) and watermark PDF generation from `fpdf` to `fpdf2`.
- Updated `gettext` translation domain to `messages` (`en_US` and `it_IT`).

### Fixed
- Fixed aspect ratio calculation when editing width or height in the GUI.
- Prevented duplicate signal connections on the primary action button in `MainWindow`.
- Restored loading of saved logo dimensions and coordinates from `<logo>.json` metadata on startup.

### Removed
- Removed legacy INI `files/config.conf`, root-level module layout, and obsolete configuration files.

## - 2025-09-15

### Added
- Aspect ratio option during logo PDF creation from image.
- `Paths` helper class and `scripts` Git submodule.

### Changed
- General refactoring, unit test fixes, and Pylint/Ruff alignment.

## - 2021-09-13

### Added
- Initial release (`addpdflogo-py`) usable from terminal on a file list or directory.

[keep-a-changelog]: https://keepachangelog.com/en/1.1.0/
[semver]: https://semver.org/spec/v2.0.0.html
[Unreleased]: https://github.com/willygroup/logo2pdf/compare/v0.3.0...HEAD
[v0.3.0]: https://github.com/willygroup/logo2pdf/compare/v0.2.0...v0.3.0
[v0.2.0]: https://github.com/willygroup/logo2pdf/compare/v0.1.0...v0.2.0
[v0.1.0]: https://github.com/willygroup/logo2pdf/releases/tag/v0.1.0


