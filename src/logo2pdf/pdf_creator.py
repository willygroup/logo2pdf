"""Provides methods to merge a logo watermark onto PDF documents using pypdf."""

import logging
from pathlib import Path

from pypdf import PageObject, PdfReader, PdfWriter, Transformation
from pypdf.errors import PyPdfError
from pypdf.generic import RectangleObject

from logo2pdf.paths import Paths

logger = logging.getLogger(__name__)


class PdfCreator:
    def __init__(self, logo_file: str | Path) -> None:
        self.logo_file: Path = Path(logo_file)
        self.output_dir: Path = Paths.out("logo")
        self.input_dir: Path = Paths.out("nologo")
        self.file_list: list[Path] = []
        self.from_directory: bool = False

    def read_directory_content(self) -> None:
        if not self.input_dir.is_dir():
            return
        for entry in sorted(self.input_dir.iterdir()):
            if entry.is_file() and entry.suffix.lower() == ".pdf":
                self.file_list.append(entry)
        self.from_directory = True

    def set_file_list(self, file_list: list[str | Path]) -> None:
        for file_item in file_list:
            path = Path(file_item)
            if path.suffix.lower() == ".pdf":
                self.file_list.append(path)

    def process_files(self) -> int:
        n_files = 0
        self.output_dir.mkdir(parents=True, exist_ok=True)
        for input_file in self.file_list:
            output_file = self.output_dir / f"{input_file.stem}_logo{input_file.suffix}"
            if self.create_watermark(
                input_pdf=input_file,
                output=output_file,
                watermark=self.logo_file,
            ):
                n_files += 1
                if self.from_directory:
                    input_file.unlink(missing_ok=True)
        return n_files

    def create_watermark(
        self,
        input_pdf: str | Path,
        output: str | Path,
        watermark: str | Path,
    ) -> bool:
        try:
            watermark_obj = PdfReader(str(watermark))
            watermark_page: PageObject = watermark_obj.pages[0]
            if watermark_page.rotation:  # pylint: disable=no-member
                temp_writer = PdfWriter()
                watermark_page = temp_writer.add_page(watermark_page)
                watermark_page.transfer_rotation_to_content()
        except (OSError, IndexError, PyPdfError) as exc:
            logger.error("Failed to load watermark file %s: %s", watermark, exc)
            return False

        try:
            with Path(input_pdf).open("rb") as pdf_stream:
                pdf_reader = PdfReader(pdf_stream)
                pdf_writer = PdfWriter()

                for page in pdf_reader.pages:
                    dest_page = pdf_writer.add_page(page)
                    self._merge_watermark(dest_page, watermark_page)

                with Path(output).open("wb") as out_stream:
                    pdf_writer.write(out_stream)
            logger.info("Created watermarked PDF: %s", output)
            return True
        except (OSError, PyPdfError) as exc:
            logger.error("Failed to watermark %s -> %s: %s", input_pdf, output, exc)
            return False

    @staticmethod
    def _merge_watermark(page: PageObject, watermark: PageObject) -> None:
        """Keep the logo's size and offsets from the displayed top left."""
        box = page.cropbox
        rotation = page.rotation % 360
        origin = {
            0: box.upper_left,
            90: box.lower_left,
            180: box.lower_right,
            270: box.upper_right,
        }[rotation]
        transform = (
            Transformation()
            .translate(-float(watermark.cropbox.left), -float(watermark.cropbox.top))
            .rotate(rotation)
            .translate(float(origin[0]), float(origin[1]))
        )

        x1, y1 = transform.apply_on(watermark.trimbox.lower_left)
        x2, y2 = transform.apply_on(watermark.trimbox.upper_right)
        saved_trimbox = watermark.trimbox
        try:
            watermark.trimbox = RectangleObject(
                (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
            )
            page.merge_transformed_page(watermark, transform)
        finally:
            watermark.trimbox = saved_trimbox

    @staticmethod
    def checks_valid_pdf(input_file: str | Path) -> bool:
        try:
            with Path(input_file).open("rb") as file_obj:
                reader = PdfReader(file_obj)
                _ = len(reader.pages)
            return True
        except (OSError, PyPdfError):
            return False
