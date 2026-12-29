import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfWriter

from logo2pdf.paths import Paths
from logo2pdf.pdf_creator import PdfCreator
from logo2pdf.pdf_logo_creator import PdfLogoCreator, Point
from tests.commons import (
    TEST_DIRECTORY,
    create_directory,
    create_logo_file,
    create_pdf_file,
    prepare_env,
    restore_env,
)


class TestPdfCreatorMethods(unittest.TestCase):
    """Testing PdfCreator."""

    def test_init(self) -> None:
        tmp_dir = prepare_env("pdf_creator_init")
        try:
            logo_path = TEST_DIRECTORY / "test_files" / "logo.pdf"
            pdf_creator = PdfCreator(logo_path)
            self.assertEqual(pdf_creator.logo_file, logo_path)
            self.assertEqual(pdf_creator.output_dir, Paths.out("logo"))
            self.assertEqual(pdf_creator.input_dir, tmp_dir / "output" / "nologo")
            self.assertEqual(pdf_creator.file_list, [])
            self.assertFalse(pdf_creator.from_directory)
        finally:
            restore_env(tmp_dir)

    def test_set_file_list(self) -> None:
        tmp_dir = prepare_env("pdf_creator_set_file_list")
        try:
            pdf_list: list[str | Path] = ["file1.pdf", "file2.pxf", "file3.pdf"]
            pdf_creator = PdfCreator(TEST_DIRECTORY / "test_files" / "logo.pdf")
            pdf_creator.set_file_list(pdf_list)
            self.assertEqual([Path("file1.pdf"), Path("file3.pdf")], pdf_creator.file_list)
        finally:
            restore_env(tmp_dir)

    def test_read_directory_content(self) -> None:
        tmp_dir = prepare_env("pdf_creator_read_dir_content")
        try:
            create_pdf_file(tmp_dir / "file1.pdf")
            create_pdf_file(tmp_dir / "file2.pxf", valid=False)
            create_pdf_file(tmp_dir / "file3.pdf")
            pdf_creator = PdfCreator(TEST_DIRECTORY / "test_files" / "logo.pdf")
            pdf_creator.input_dir = tmp_dir
            pdf_creator.read_directory_content()
            expected = [tmp_dir / "file1.pdf", tmp_dir / "file3.pdf"]
            self.assertEqual(expected, pdf_creator.file_list)
        finally:
            restore_env(tmp_dir)

    def test_create_watermark(self) -> None:
        tmp_dir = prepare_env("pdf_creator_create_watermark")
        try:
            input_pdf = tmp_dir / "nologo_file.pdf"
            output_pdf = tmp_dir / "logo_file.pdf"
            logo = TEST_DIRECTORY / "test_files" / "logo.pdf"
            create_pdf_file(input_pdf)
            pdf_creator = PdfCreator(logo)
            self.assertTrue(pdf_creator.create_watermark(input_pdf, output_pdf, logo))
            self.assertTrue(output_pdf.exists())
        finally:
            restore_env(tmp_dir)

    def test_watermark_preserves_mixed_page_formats(self) -> None:
        formats = [
            (595, 842, 0),
            (792, 612, 0),
            (420, 420, 90),
            (612, 792, 180),
            (595, 842, 270),
            (842, 1191, 0),
        ]
        with TemporaryDirectory() as directory:
            dir_path = Path(directory)
            logo = dir_path / "logo.pdf"
            image = TEST_DIRECTORY / "test_files" / "image_logo.png"
            PdfLogoCreator(image, logo, Point(30, 15), Point(10, 20))
            source = dir_path / "mixed.pdf"
            output = dir_path / "watermarked.pdf"
            writer = PdfWriter()
            for width, height, rotation in formats:
                writer.add_blank_page(width, height)
                if rotation:
                    writer.pages[-1].rotate(rotation)
            writer.pages[-1].cropbox.lower_left = (12, 20)
            writer.pages[-1].cropbox.upper_right = (810, 1150)
            with source.open("wb") as stream:
                writer.write(stream)

            self.assertTrue(PdfCreator(logo).create_watermark(source, output, logo))
            inspected_writer = PdfWriter(clone_from=str(output))
            pages = inspected_writer.pages
            self.assertEqual(len(pages), len(formats))
            for page, expected in zip(pages, formats, strict=True):
                with self.subTest(expected=expected):
                    box = page.mediabox
                    self.assertEqual((box.width, box.height, page.rotation), expected)
                    page.transfer_rotation_to_content()
                    images: list[list[float]] = []

                    def record_image(
                        operator: bytes,
                        _args: object,
                        matrix: list[float],
                        _text_matrix: object,
                        captured: list[list[float]] = images,
                    ) -> None:
                        if operator == b"Do":
                            captured.append(matrix)

                    page.extract_text(visitor_operand_before=record_image)
                    self.assertEqual(len(images), 1)
                    width, skew_y, skew_x, height, x, y = images[0]
                    left = x - float(page.cropbox.left)
                    top = float(page.cropbox.top) - y - height
                    self.assertAlmostEqual(skew_x, 0)
                    self.assertAlmostEqual(skew_y, 0)
                    for points, mm in zip(
                        (width, height, left, top), (30, 15, 10, 20), strict=True
                    ):
                        self.assertAlmostEqual(points, mm * 72 / 25.4, delta=0.02)

    def test_create_watermark_not_existing_logo(self) -> None:
        tmp_dir = prepare_env("pdf_creator_missing_logo")
        try:
            input_pdf = tmp_dir / "nologo_file.pdf"
            output_pdf = tmp_dir / "logo_file.pdf"
            logo = tmp_dir / "invalid_logo.pdf"
            pdf_creator = PdfCreator(logo)
            self.assertFalse(pdf_creator.create_watermark(input_pdf, output_pdf, logo))
            self.assertFalse(output_pdf.exists())
        finally:
            restore_env(tmp_dir)

    def test_process_files(self) -> None:
        tmp_dir = prepare_env("pdf_creator_process_files")
        try:
            output_dir = tmp_dir / "withlogo"
            input_dir = tmp_dir / "no_logo"
            file_1 = input_dir / "file1.pdf"
            file_2 = input_dir / "file2.pdf"
            file_3 = input_dir / "file3.pxf"
            file_4 = input_dir / "file4.pdf"

            logo_file = tmp_dir / "logo.pdf"
            create_logo_file(logo_file)
            create_directory(input_dir)
            create_directory(output_dir)
            create_pdf_file(file_1)
            create_pdf_file(file_2, valid=False)
            create_pdf_file(file_3, valid=False)
            create_pdf_file(file_4)

            pdf_creator = PdfCreator(logo_file)
            pdf_creator.input_dir = input_dir
            pdf_creator.output_dir = output_dir
            pdf_creator.read_directory_content()

            n_files = pdf_creator.process_files()
            self.assertEqual(n_files, 2)
            self.assertFalse(file_1.exists())
            self.assertTrue(file_2.exists())
            self.assertTrue(file_3.exists())
            self.assertFalse(file_4.exists())
            self.assertTrue((output_dir / "file1_logo.pdf").exists())
            self.assertFalse((output_dir / "file2_logo.pdf").exists())
            self.assertFalse((output_dir / "file3_logo.pxf").exists())
            self.assertTrue((output_dir / "file4_logo.pdf").exists())
        finally:
            restore_env(tmp_dir)

    def test_checks_valid_pdf(self) -> None:
        tmp_dir = prepare_env("pdf_creator_checks_valid_pdf")
        try:
            file_1 = tmp_dir / "file1.pdf"
            file_2 = tmp_dir / "file2.pxf"
            file_3 = tmp_dir / "file3.pdf"
            create_pdf_file(file_1)
            create_pdf_file(file_2)
            create_pdf_file(file_3, valid=False)

            self.assertTrue(PdfCreator.checks_valid_pdf(file_1))
            self.assertTrue(PdfCreator.checks_valid_pdf(file_2))
            self.assertFalse(PdfCreator.checks_valid_pdf(file_3))
        finally:
            restore_env(tmp_dir)


if __name__ == "__main__":
    unittest.main()
