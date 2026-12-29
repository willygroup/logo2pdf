import unittest

from logo2pdf.pdf_logo_creator import PdfLogoCreator, Point
from tests.commons import TEST_DIRECTORY, prepare_env, restore_env


class TestPdfLogoCreatorMethods(unittest.TestCase):
    """Testing PdfLogoCreator."""

    def test_pdflogocreator_init(self) -> None:
        tmp_dir = prepare_env("pdflogocreator")
        image_file = TEST_DIRECTORY / "test_files" / "image_logo.png"
        output_file = tmp_dir / "test.pdf"
        try:
            pdf_logo = PdfLogoCreator(image_file, output_file, Point(50, 50), Point(6, 6))
            self.assertIsNotNone(pdf_logo)
            self.assertTrue(output_file.exists())
        finally:
            restore_env(tmp_dir)

    def test_pdflogocreator_not_existent_image(self) -> None:
        tmp_dir = prepare_env("pdflogocreator_not_existent")
        image_file = tmp_dir / "missing_logo.png"
        output_file = tmp_dir / "test.pdf"
        try:
            pdf_logo = PdfLogoCreator.create_pdf_logo_creator(
                image_file, output_file, Point(50, 50), Point(6, 6)
            )
            self.assertIsNone(pdf_logo)
            self.assertFalse(output_file.exists())
        finally:
            restore_env(tmp_dir)

    def test_pdflogocreator_not_valid_image(self) -> None:
        tmp_dir = prepare_env("pdflogocreator_invalid")
        image_file = TEST_DIRECTORY / "test_files" / "image_invalid.png"
        output_file = tmp_dir / "test.pdf"
        try:
            pdf_logo = PdfLogoCreator.create_pdf_logo_creator(
                image_file, output_file, Point(50, 50), Point(6, 6)
            )
            self.assertIsNone(pdf_logo)
            self.assertFalse(output_file.exists())
        finally:
            restore_env(tmp_dir)


if __name__ == "__main__":
    unittest.main()
