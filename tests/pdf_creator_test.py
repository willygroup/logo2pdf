import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PyPDF2 import PdfReader, PdfWriter

from modules.paths import Paths
from modules.pdf_creator import PdfCreator
from modules.pdf_logo_creator import PdfLogoCreator, Point
from tests.commons import (
    create_directory,
    create_logo_file,
    create_pdf_file,
    prepare_env,
    restore_env,
    test_directory,
)


class TestPdfCreatorMethods(unittest.TestCase):
    """
    Testing PdfCreator
    """

    def test_init(self):
        """
        Init method test
        """

        tmp_dir = prepare_env("pdf_creator_init")
        Paths.init(tmp_dir)
        try:
            pdf_creator = PdfCreator(os.path.join(test_directory, "logo.pdf"))

            self.assertEqual(
                pdf_creator.logo_file, os.path.join(test_directory, "logo.pdf")
            )
            self.assertEqual(pdf_creator.output_dir, Paths.out("logo"))
            self.assertEqual(
                pdf_creator.input_dir, os.path.join(tmp_dir, "output", "nologo")
            )
            self.assertEqual(pdf_creator.file_list, [])
            self.assertEqual(pdf_creator.from_directory, False)

        except Exception as e:
            print(e)
            self.fail()

        finally:
            restore_env(tmp_dir)

    def test_set_file_list(self):
        """
        set_file method test
        """
        tmp_dir = prepare_env("pdf_creator_set_file_list")
        try:
            pdf_list = ["file1.pdf", "file2.pxf", "file3.pdf"]
            pdf_creator = PdfCreator(os.path.join(test_directory, "logo.pdf"))
            pdf_creator.set_file_list(pdf_list)

            expected = ["file1.pdf", "file3.pdf"]

            self.assertEqual(expected, pdf_creator.file_list)

        except Exception as e:
            print(e)
            self.fail()

        finally:
            restore_env(tmp_dir)

    def test_read_directory_content(self):
        """
        read_directory_content method test
        """
        tmp_dir = prepare_env("pdf_creator_read_dir_content")

        try:
            # create 3 file on tmp directory
            create_pdf_file(os.path.join(tmp_dir, "file1.pdf"))
            create_pdf_file(os.path.join(tmp_dir, "file2.pxf"), False)
            create_pdf_file(os.path.join(tmp_dir, "file3.pdf"))
            pdf_creator = PdfCreator(os.path.join(test_directory, "logo.pdf"))
            # forcing input directory
            pdf_creator.input_dir = tmp_dir

            pdf_creator.read_directory_content()

            expected = [
                os.path.join(tmp_dir, "file3.pdf"),
                os.path.join(tmp_dir, "file1.pdf"),
            ]

            self.assertEqual(sorted(expected), sorted(pdf_creator.file_list))

        except Exception as e:
            print(e)
            self.fail()

        finally:
            restore_env(tmp_dir)

    def test_create_watermark(self):
        """
        create_watermark method test
        """
        tmp_dir = prepare_env("pdf_creator_create_watermark")
        Paths.init(tmp_dir)

        try:
            input_pdf = os.path.join(tmp_dir, "nologo_file.pdf")
            output_pdf = os.path.join(tmp_dir, "logo_file.pdf")

            logo = os.path.join(test_directory, "test_files", "logo.pdf")

            create_pdf_file(input_pdf)

            pdf_creator = PdfCreator(os.path.join(test_directory, "logo.pdf"))
            pdf_creator.from_directory = True

            pdf_creator.create_watermark(input_pdf, output_pdf, logo)

            # outputfile does  exist
            self.assertTrue(Path(output_pdf).exists())

        except Exception as e:
            print(e)
            self.fail()

        finally:
            restore_env(tmp_dir)

    def test_watermark_preserves_mixed_page_formats(self):
        formats = [
            (595, 842, 0),
            (792, 612, 0),
            (420, 420, 90),
            (612, 792, 180),
            (595, 842, 270),
            (842, 1191, 0),
        ]
        with TemporaryDirectory() as directory:
            logo = os.path.join(directory, "logo.pdf")
            image = os.path.join(test_directory, "test_files", "image_logo.png")
            PdfLogoCreator(image, logo, Point(30, 15), Point(10, 20))
            source = Path(directory) / "mixed.pdf"
            output = Path(directory) / "watermarked.pdf"
            writer = PdfWriter()
            for width, height, rotation in formats:
                writer.add_blank_page(width, height)
                if rotation:
                    writer.pages[-1].rotate(rotation)
            # The visible area need not start at the media box origin.
            writer.pages[-1].cropbox.lower_left = (12, 20)
            writer.pages[-1].cropbox.upper_right = (810, 1150)
            with source.open("wb") as stream:
                writer.write(stream)

            self.assertTrue(PdfCreator(logo).create_watermark(source, output, logo))
            pages = PdfReader(output).pages
            self.assertEqual(len(pages), len(formats))
            for page, expected in zip(pages, formats):
                with self.subTest(expected=expected):
                    box = page.mediabox
                    self.assertEqual((box.width, box.height, page.rotation), expected)
                    # Check the position in the viewer, not just a nonempty stream.
                    page.transfer_rotation_to_content()
                    images = []

                    def record_image(operator, _args, matrix, _text_matrix):
                        if operator == b"Do":
                            images.append(matrix)

                    page.extract_text(visitor_operand_before=record_image)
                    self.assertEqual(len(images), 1)
                    width, skew_y, skew_x, height, x, y = images[0]
                    left = x - float(page.cropbox.left)
                    top = float(page.cropbox.top) - y - height
                    self.assertAlmostEqual(skew_x, 0)
                    self.assertAlmostEqual(skew_y, 0)
                    for points, mm in zip((width, height, left, top), (30, 15, 10, 20)):
                        self.assertAlmostEqual(points, mm * 72 / 25.4, delta=0.02)

    def test_create_watermark_not_existing_logo(self):
        """
        create_watermark method test with no file
        """
        tmp_dir = prepare_env("pdf_creator_create_watermark_not_existing_logo")
        Paths.init(tmp_dir)

        try:
            input_pdf = os.path.join(tmp_dir, "nologo_file.pdf")
            output_pdf = os.path.join(tmp_dir, "logo_file.pdf")

            logo = os.path.join(tmp_dir, "invalid_logo.pdf")

            pdf_creator = PdfCreator(logo)
            pdf_creator.from_directory = True

            pdf_creator.create_watermark(input_pdf, output_pdf, logo)

            # outputfile does  exist
            self.assertFalse(Path(output_pdf).exists())

        except Exception as e:
            print(e)
            self.fail()

        finally:
            restore_env(tmp_dir)

    def test_process_files(self):
        tmp_dir = prepare_env("pdf_creator_process_files")

        try:
            output_dir = os.path.join(tmp_dir, "withlogo")
            input_dir = os.path.join(tmp_dir, "no_logo")
            file_1 = os.path.join(input_dir, "file1.pdf")
            file_2 = os.path.join(input_dir, "file2.pdf")
            file_3 = os.path.join(input_dir, "file3.pxf")
            file_4 = os.path.join(input_dir, "file4.pdf")

            file_1_out = os.path.join(output_dir, "file1_logo.pdf")
            file_2_out = os.path.join(output_dir, "file2_logo.pdf")
            file_3_out = os.path.join(output_dir, "file3_logo.pxf")
            file_4_out = os.path.join(output_dir, "file4_logo.pdf")

            logo_file = os.path.join(tmp_dir, "logo.pdf")
            create_logo_file(logo_file)

            create_directory(input_dir)
            create_directory(output_dir)
            create_pdf_file(file_1)
            create_pdf_file(file_2, False)
            create_pdf_file(file_3, False)
            create_pdf_file(file_4)

            pdf_creator = PdfCreator(os.path.join(test_directory, "logo.pdf"))

            pdf_creator.input_dir = input_dir
            pdf_creator.output_dir = output_dir
            pdf_creator.logo_file = logo_file
            pdf_creator.read_directory_content()

            n_files = pdf_creator.process_files()

            self.assertTrue(n_files == 2)

            self.assertFalse(Path(file_1).exists())
            self.assertTrue(Path(file_2).exists())
            self.assertTrue(Path(file_3).exists())
            self.assertFalse(Path(file_4).exists())

            self.assertTrue(Path(file_1_out).exists())
            self.assertFalse(Path(file_2_out).exists())
            self.assertFalse(Path(file_3_out).exists())
            self.assertTrue(Path(file_4_out).exists())

        except Exception as e:
            print(e)
            self.fail()

        finally:
            restore_env(tmp_dir)

    def test_checks_valid_pdf(self):
        tmp_dir = prepare_env("pdf_creator_checks_valid_pdf")

        try:
            file_1 = os.path.join(tmp_dir, "file1.pdf")
            file_2 = os.path.join(tmp_dir, "file2.pxf")
            file_3 = os.path.join(tmp_dir, "file3.pdf")

            create_pdf_file(file_1)
            create_pdf_file(file_2)
            create_pdf_file(file_3, False)

            self.assertTrue(PdfCreator.checks_valid_pdf(file_1))
            self.assertTrue(PdfCreator.checks_valid_pdf(file_2))
            self.assertFalse(PdfCreator.checks_valid_pdf(file_3))

        except Exception as e:
            print(e)
            self.fail()

        finally:
            restore_env(tmp_dir)


if __name__ == "__main__":
    unittest.main()
