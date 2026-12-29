# logo2pdf

[![CI][ci-badge]][ci-workflow]
[![License: MIT][license-badge]][license-file]
[![Python 3.10+][python-badge]][python-org]

Desktop and command-line application built with Python and PySide6 to add watermark logos to PDF files while preserving page orientation and dimensions.

## Features

* **Drag & Drop GUI:** Drop one or more PDF files onto the target area to apply the active watermark logo automatically.
* **Custom Logo Creator:** Drop a PNG/JPG image, configure dimensions (with optional aspect ratio lock) and X/Y offsets in millimeters, generate a watermark PDF, and save it as the default logo.
* **Headless CLI Mode:** Automate batch watermarking from the terminal on a directory (`output/nologo/`) or an explicit file list.
* **Localization:** Built-in English (`en_US`) and Italian (`it_IT`) translations via `gettext`.

## Installation

### Prerequisites

* Python **3.10** or higher
* `pip` and `venv`
* *(Optional)* GNU `gettext` tools (`xgettext`, `msgfmt`) or Poedit for editing translations

### Local Setup

```bash
git clone --recurse-submodules https://github.com/willygroup/logo2pdf.git
cd logo2pdf

# Linux / macOS:
source ./scripts/create_python_venv_linux.sh
# Windows (PowerShell):
.\scripts\create_python_venv_win.ps1
```

## Usage

Run the application via the installed console scripts or as a Python module:

```bash
# GUI mode:
logo2pdf-gui
# or
python -m logo2pdf

# Headless CLI mode (processes all PDFs in output/nologo/ and removes processed inputs):
logo2pdf --headless
# or
python -m logo2pdf --headless
```

### CLI Options

| Flag | Description |
| :--- | :--- |
| `--headless` | Run in command-line mode without opening the GUI. |
| `--logo <path>` | Override the watermark PDF path or filename in `files/logos/`. |
| `files` | Optional positional list of PDF files to watermark in headless mode. |

### Configuration (`files/config.json`)

Default runtime settings are stored in `files/config.json`:

```json
{
  "language": "auto",
  "logo_name": "willygroup"
}
```

## API Reference

* `logo2pdf.pdf_creator.PdfCreator`: Validates PDFs, reads directory/file queues, and merges watermark pages onto target documents while preserving page size and rotation.
* `logo2pdf.pdf_logo_creator.PdfLogoCreator`: Generates an A4 watermark PDF from a source image with configurable millimeter dimensions and X/Y offsets.
* `logo2pdf.logo_metadata.LogoMetadata`: Loads and persists per-logo JSON metadata (`<logo>.json`) storing dimensions, position, and aspect ratio settings.
* `logo2pdf.config.Config`: Manages runtime configuration (`files/config.json`) for active logo selection and interface language.
* `logo2pdf.paths.Paths`: Resolves runtime assets (`files/config.json`, `files/locale`, `files/logos`, `output/`) across source installs and PyInstaller bundles.

## Development & Quality Checks

Install pre-commit hooks:

```bash
pre-commit install
```

Run quality checks and tests manually:

```bash
ruff format --check src tests
ruff check src tests
pylint src tests
pyright
coverage run -m unittest discover -v -s tests -p "*_test.py"
coverage report
```

### Updating Translations

```bash
xgettext --from-code=UTF-8 -o files/locale/it_IT/LC_MESSAGES/messages.po \$(git ls-files 'src/*.py')
msgfmt files/locale/it_IT/LC_MESSAGES/messages.po -o files/locale/it_IT/LC_MESSAGES/messages.mo
msgfmt files/locale/en_US/LC_MESSAGES/messages.po -o files/locale/en_US/LC_MESSAGES/messages.mo
```

## Building Standalone Executables & Installers

* **Linux (`makeself`)**:
  ```bash
  ./scripts/create_exe.sh
  ./scripts/create_installer.sh
  ```
* **Windows (PyInstallerInstallForge)**:
  ```powershell
  .\scripts\create_exe.ps1
  python .\scripts\compile_installforge.py
  ```

## License

Distributed under the MIT License. See [LICENSE][license-file] for details.

[ci-badge]: https://github.com/willygroup/logo2pdf/actions/workflows/ci.yml/badge.svg
[ci-workflow]: https://github.com/willygroup/logo2pdf/actions/workflows/ci.yml
[license-badge]: https://img.shields.io/badge/License-MIT-yellow.svg
[license-file]: LICENSE
[python-badge]: https://img.shields.io/badge/python-3.10%2B-blue.svg
[python-org]: https://www.python.org/downloads/
