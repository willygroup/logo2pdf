"""Create a PDF watermark containing a logo image using fpdf2."""

import logging
from dataclasses import dataclass
from pathlib import Path

from fpdf import FPDF
from fpdf.errors import FPDFException

logger = logging.getLogger(__name__)


@dataclass
class Point:
    x: float
    y: float


class PdfLogoCreator:
    def __init__(
        self,
        logo_file: str | Path,
        output_file: str | Path,
        dimension: Point,
        position: Point | None = None,
    ) -> None:
        self.logo_file: Path = Path(logo_file)
        self.output_file: Path = Path(output_file)
        self.logo_dimension: Point = dimension
        self.logo_position: Point = position if position is not None else Point(5, 5)
        self.create_pdf_logo()

    @classmethod
    def create_pdf_logo_creator(
        cls,
        logo_file: str | Path,
        output_file: str | Path,
        dimension: Point,
        position: Point | None = None,
    ) -> "PdfLogoCreator | None":
        try:
            return cls(logo_file, output_file, dimension, position)
        except (FileNotFoundError, OSError, RuntimeError, FPDFException) as exc:
            logger.error("Failed to create PDF logo from %s: %s", logo_file, exc)
            return None

    def create_pdf_logo(self) -> None:
        if not self.logo_file.is_file():
            raise FileNotFoundError(f"Logo image not found: {self.logo_file}")

        pdf = FPDF(orientation="P", unit="mm", format="A4")
        pdf.add_page()
        pdf.set_xy(self.logo_position.x, self.logo_position.y)
        pdf.image(
            str(self.logo_file),
            w=self.logo_dimension.x,
            h=self.logo_dimension.y,
        )
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        pdf.output(str(self.output_file))
