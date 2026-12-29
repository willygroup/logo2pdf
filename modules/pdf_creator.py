"""
Provides methods to create PDFs
"""

import os
from copy import copy

from PyPDF2 import PdfWriter, PdfReader, Transformation
from PyPDF2.generic import RectangleObject
import PyPDF2

from modules.paths import Paths


class PdfCreator:
    def __init__(self, logo_file):
        self.logo_file = logo_file
        self.output_dir = Paths.out("logo")
        self.input_dir = Paths.out("nologo")
        self.file_list = []
        self.from_directory = False

    def read_directory_content(self):
        for file in os.listdir(self.input_dir):
            if file.endswith(".pdf"):
                self.file_list.append(os.path.join(self.input_dir, file))
        self.from_directory = True

    def set_file_list(self, file_list):
        for file in file_list:
            if file.endswith(".pdf"):
                self.file_list.append(file)

    def process_files(self) -> int:
        n_files = 0
        for file in self.file_list:

            input_file = file
            filename = os.path.basename(file)
            val0, val1 = filename.rsplit(".", 1)
            output_file = f"{val0}_logo.{val1}"

            output_file = os.path.join(self.output_dir, output_file)
            if self.create_watermark(
                input_pdf=input_file, output=output_file, watermark=self.logo_file
            ):
                n_files = n_files + 1
                # remove the file only if reading from nologo directory
                if self.from_directory:
                    os.remove(input_file)
        return n_files

    def create_watermark(self, input_pdf, output, watermark) -> bool:

        try:
            watermark_obj = PdfReader(watermark)
            watermark_page = watermark_obj.pages[0]
        except Exception as e:
            print("failed to load watermark file: ", watermark)
            print(e)
            return False

        with open(input_pdf, "rb") as pdf:
            try:
                pdf_reader = PdfReader(pdf)
                pdf_writer = PdfWriter()
            except Exception as e:
                print("failed to initialize pdf_reader or writer: ", input_pdf)
                print(e)
                return False

            # Watermark all the pages
            for page in pdf_reader.pages:
                self._merge_watermark(page, watermark_page)
                pdf_writer.add_page(page)

            print(f"output: {output}")

            try:
                with open(output, "wb") as out:
                    _res = pdf_writer.write(out)

                    return True
            except Exception:
                print("Error writing to pdf output file")
                return False

    @staticmethod
    def _merge_watermark(page, watermark):
        """Keep the logo's size and offsets from the displayed top left."""
        mark = copy(watermark)
        if mark.rotation:
            mark.transfer_rotation_to_content()
        box = page.cropbox
        rotation = page.rotation % 360
        # PDF viewers rotate clockwise. Rotate only the mark back, so the
        # page's own rotation, content and annotations stay in place.
        origin = {
            0: box.upper_left,
            90: box.lower_left,
            180: box.lower_right,
            270: box.upper_right,
        }[rotation]
        transform = (
            Transformation()
            .translate(-float(mark.cropbox.left), -float(mark.cropbox.top))
            .rotate(rotation)
            .translate(float(origin[0]), float(origin[1]))
        )
        mark.add_transformation(transform)

        # merge_page clips to the mark's trim box in destination coordinates.
        x1, y1 = transform.apply_on(mark.trimbox.lower_left)
        x2, y2 = transform.apply_on(mark.trimbox.upper_right)
        mark.trimbox = RectangleObject(
            (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
        )
        page.merge_page(mark)

    @staticmethod
    def checks_valid_pdf(input_file) -> bool:
        try:
            with open(input_file, "rb") as file:
                PyPDF2.PdfReader(file)
            return True
        except Exception:
            return False
