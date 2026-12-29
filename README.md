# logo2pdf

Desktop and command-line application built with Python and [PySide6] to add watermark logos to PDF files while preserving page orientation and dimensions.

## Features

- **Drag & Drop GUI:** Drop one or more PDF files onto the target area to apply the active watermark logo automatically.
- **Custom Logo Creator:** Drop a PNG/JPG image, configure dimensions (with optional aspect ratio lock) and X/Y offsets in millimeters, generate a watermark PDF, and save it as the default logo.
- **Headless CLI Mode:** Automate batch watermarking from the terminal on a directory (`output/nologo/`) or explicit file list.
- **Localization:** Built-in English (`en_US`) and Italian (`it_IT`) translations via `gettext`.

## Requirements

- Python `>= 3.10`
- *(Optional)* GNU `gettext` tools (`xgettext`, `msgfmt`) or [Poedit] for editing translations

## Installation & Setup

### Linux / macOS

```bash
git clone --recurse-submodules https://github.com/willygroup/logo2pdf.git
cd logo2pdf
source ./scripts/create_python_venv_linux.sh
```

### Windows (PowerShell)

```powershell
git clone --recurse-submodules https://github.com/willygroup/logo2pdf.git
cd logo2pdf
.\scripts\create_python_venv_win.ps1
```

## Usage

### GUI Mode

```bash
python -m logo2pdf
```

### Headless CLI Mode

- **Process all PDFs in `output/nologo/`** *(note: processed input files in `output/nologo/` are removed after watermarking)*:
  ```bash
  python -m logo2pdf --headless
  ```
- **Process specific PDF files**:
  ```bash
  python -m logo2pdf --headless document1.pdf document2.pdf
  ```
- **Override the watermark logo**:
  ```bash
  python -m logo2pdf --headless --logo custom_logo.pdf document1.pdf
  ```

### Localization

Set `language` in `files/config.json` (`"auto"`, `"en_US"`, or `"it_IT"`), or override via environment variables on Linux:

```bash
LANG=it_IT.UTF-8 python -m logo2pdf
LANG=en_US.UTF-8 python -m logo2pdf
```

To compile `.po` translation files into `.mo`:

```bash
msgfmt files/locale/it_IT/LC_MESSAGES/messages.po -o files/locale/it_IT/LC_MESSAGES/messages.mo
msgfmt files/locale/en_US/LC_MESSAGES/messages.po -o files/locale/en_US/LC_MESSAGES/messages.mo
```

## Development & Quality Checks

```bash
ruff format --check src tests
ruff check src tests
pylint src
pyright
coverage run -m unittest discover -v -s tests -p "*_test.py"
coverage report
```

## Building Standalone Executables & Installers

- **Linux (`makeself`)**:
  ```bash
  ./scripts/create_exe.sh
  ./scripts/create_installer.sh
  ```
- **Windows (PyInstallerInstallForge)**:
  ```powershell
  .\scripts\create_exe.ps1
  python .\scripts\compile_installforge.py
  ```

## License

This project is licensed under the MIT License — see the [LICENSE] file for details.

[PySide6]: https://doc.qt.io/qtforpython-6/
[Poedit]: https://poedit.net/
[LICENSE]: LICENSE
