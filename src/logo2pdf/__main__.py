#! /usr/bin/env python
"""Entry point for logo2pdf GUI and headless CLI execution."""

import argparse
import logging
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from logo2pdf import __package_name__
from logo2pdf.config import Config
from logo2pdf.gui.main_window import MainWindow
from logo2pdf.paths import Paths
from logo2pdf.pdf_creator import PdfCreator
from logo2pdf.utils import create_environment, open_directory

logger = logging.getLogger(__name__)


def _setup_logging() -> None:
    Paths.files.mkdir(parents=True, exist_ok=True)
    log_file = Paths.file(f"{__package_name__}.log")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)-15s `%(name)s` => '%(message)s'",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def execute_from_commandline(
    config: Config,
    files: list[str] | None = None,
    logo_override: str | None = None,
) -> int:
    """Execute watermark processing from the command line without GUI."""
    if logo_override:
        logo_path = Path(logo_override)
        if not logo_path.is_file():
            logo_path = Paths.logo(logo_override)
    else:
        logo_path = Paths.logo(f"{config.config_logo_name}.pdf")

    if not logo_path.is_file() or not PdfCreator.checks_valid_pdf(logo_path):
        logger.error("Invalid or missing logo PDF: %s", logo_path)
        return 1

    pdf_creator = PdfCreator(logo_path)
    if files:
        pdf_creator.set_file_list([Path(item) for item in files])
    else:
        pdf_creator.read_directory_content()

    processed_files = pdf_creator.process_files()
    if processed_files > 0:
        logger.info("%d files processed", processed_files)
        open_directory(Paths.out("logo"))
        return 0

    logger.info("No file processed")
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog=__package_name__,
        description="Add a watermark logo to PDF files (GUI or headless CLI).",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run in command-line mode without opening the GUI.",
    )
    parser.add_argument(
        "--logo",
        default=None,
        help="Optional path or filename in files/logos/ of the watermark PDF.",
    )
    parser.add_argument(
        "files",
        nargs="*",
        help="PDF files to watermark in headless mode (defaults to output/nologo).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    _setup_logging()

    config = Config(Paths.file("config.json"))
    if not config.load_config():
        logger.error("Error loading config from %s", config.filename)
        return 1

    try:
        create_environment(config.config_logo_name)
    except (OSError, ValueError) as exc:
        logger.error("Environment initialization failed: %s", exc)
        return 1

    if args.headless:
        return execute_from_commandline(config, args.files, args.logo)

    app = QApplication(sys.argv)
    window = MainWindow(config)
    window.show()
    return app.exec()


def cli_main() -> None:
    sys.exit(main(["--headless", *sys.argv[1:]]))


if __name__ == "__main__":
    sys.exit(main())
