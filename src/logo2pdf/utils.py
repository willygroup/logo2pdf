"""Environment setup and cross-platform helper utilities."""

import logging
from pathlib import Path
import platform
import subprocess

from logo2pdf.paths import Paths
from logo2pdf.pdf_creator import PdfCreator

logger = logging.getLogger(__name__)


def create_environment(default_logo_name: str = "willygroup") -> None:
    """Ensure required directories exist and verify the active default logo PDF."""
    Paths.files.mkdir(parents=True, exist_ok=True)
    Paths.logos.mkdir(parents=True, exist_ok=True)
    Paths.out("nologo").mkdir(parents=True, exist_ok=True)
    Paths.out("logo").mkdir(parents=True, exist_ok=True)

    logo_file = Paths.logo(f"{default_logo_name}.pdf")
    if not logo_file.is_file():
        raise FileNotFoundError(f"No {logo_file} file found!")
    if not PdfCreator.checks_valid_pdf(logo_file):
        raise ValueError(f"{logo_file.name} is not a valid PDF file!")


def open_directory(directory: str | Path) -> bool:
    """Open a directory in the system file explorer."""
    target = str(directory)
    os_name = platform.system()
    try:
        if os_name == "Linux":
            with subprocess.Popen(["xdg-open", target]):
                pass
        elif os_name == "Windows":
            # pylint: disable=no-member
            import os  # noqa: PLC0415

            os.startfile(target)  # type: ignore[attr-defined]
        elif os_name == "Darwin":
            with subprocess.Popen(["open", target]):
                pass
        else:
            return False
    except OSError as exc:
        logger.error("Could not open directory %s: %s", target, exc)
        return False
    return True
