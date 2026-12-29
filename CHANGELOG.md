# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog], and this project adheres to [Semantic Versioning].

## (0.3.0) - 2026-12-29

### Added
- `src/logo2pdf/` package layout with centralized `pyproject.toml` (`hatchling` backend).
- JSON configuration (`files/config.json`) supporting language selection and active default logo.
- `argparse`-based CLI options (`--headless`, `--logo`, positional file list) and structured logging.
- `.pre-commit-config.yaml`, `pyright` configuration, `logo2pdf.ifp`, and updated GitHub Actions CI (`ci.yml`).

### Changed
- Migrated PDF manipulation from `PyPDF2` to `pypdf` and watermark PDF generation from `fpdf` to `fpdf2`.
- Refactored `Paths` to use `pathlib.Path` with PyInstaller bundle support.
- Updated `gettext` translation domain to `messages` (`en_US` and `it_IT`).

### Fixed
- Fixed aspect ratio calculation when editing width or height in the GUI.
- Prevented duplicate signal connections on the primary action button in `MainWindow`.
- Restored loading of saved logo dimensions and coordinates from `<logo>.json` metadata on startup.

## (0.2.0) - 2025-09-15

### Added
- Aspect ratio option during logo PDF creation from image.
- `Paths` helper class and `scripts` Git submodule.

### Changed
- General refactoring, unit test fixes, and Pylint/Ruff alignment.

## (0.1.0) - 2021-09-13

### Added
- Initial release (`addpdflogo-py`) usable from terminal on a file list or directory.

[Keep a Changelog]: https://keepachangelog.com/en/1.1.0/
[Semantic Versioning]: https://semver.org/spec/v2.0.0.html
