import unittest
from unittest.mock import patch

from logo2pdf.__main__ import execute_from_commandline, main, parse_args
from logo2pdf.config import Config
from logo2pdf.paths import Paths
from tests.commons import (
    create_config_file,
    create_logo_file,
    create_pdf_file,
    prepare_env,
    restore_env,
)


class TestCliMethods(unittest.TestCase):
    """Testing CLI argument parsing and headless execution."""

    def test_parse_args(self) -> None:
        args = parse_args(["--headless", "--logo", "custom.pdf", "a.pdf", "b.pdf"])
        self.assertTrue(args.headless)
        self.assertEqual(args.logo, "custom.pdf")
        self.assertEqual(args.files, ["a.pdf", "b.pdf"])

    def test_execute_headless_with_explicit_files(self) -> None:
        tmp_dir = prepare_env("cli_explicit_files")
        try:
            Paths.logos.mkdir(parents=True, exist_ok=True)
            create_logo_file(Paths.logo("willygroup.pdf"))
            input_pdf = tmp_dir / "sample.pdf"
            create_pdf_file(input_pdf)

            config = Config(Paths.file("config.json"))
            config.config_logo_name = "willygroup"

            with patch("logo2pdf.__main__.open_directory") as mock_open:
                exit_code = execute_from_commandline(config, [str(input_pdf)])

            self.assertEqual(exit_code, 0)
            self.assertTrue(Paths.out("logo").joinpath("sample_logo.pdf").is_file())
            mock_open.assert_called_once_with(Paths.out("logo"))
        finally:
            restore_env(tmp_dir)

    def test_execute_headless_from_directory_and_custom_logo(self) -> None:
        tmp_dir = prepare_env("cli_dir_custom_logo")
        try:
            Paths.logos.mkdir(parents=True, exist_ok=True)
            Paths.out("nologo").mkdir(parents=True, exist_ok=True)
            create_logo_file(Paths.logo("alt_logo.pdf"))
            queued_pdf = Paths.out("nologo") / "queued.pdf"
            create_pdf_file(queued_pdf)

            config = Config(Paths.file("config.json"))
            config.config_logo_name = "willygroup"

            with patch("logo2pdf.__main__.open_directory") as mock_open:
                exit_code = execute_from_commandline(config, logo_override="alt_logo.pdf")

            self.assertEqual(exit_code, 0)
            self.assertFalse(queued_pdf.exists())
            self.assertTrue(Paths.out("logo").joinpath("queued_logo.pdf").is_file())
            mock_open.assert_called_once()
        finally:
            restore_env(tmp_dir)

    def test_execute_headless_missing_logo_returns_error(self) -> None:
        tmp_dir = prepare_env("cli_missing_logo")
        try:
            config = Config(Paths.file("config.json"))
            config.config_logo_name = "nonexistent"
            exit_code = execute_from_commandline(config)
            self.assertEqual(exit_code, 1)
        finally:
            restore_env(tmp_dir)

    def test_main_headless_end_to_end(self) -> None:
        tmp_dir = prepare_env("cli_main_e2e")
        try:
            Paths.logos.mkdir(parents=True, exist_ok=True)
            Paths.out("nologo").mkdir(parents=True, exist_ok=True)
            create_config_file(Paths.file("config.json"))
            create_logo_file(Paths.logo("willygroup.pdf"))

            with (
                patch("logo2pdf.__main__._setup_logging"),
                patch("logo2pdf.__main__.open_directory"),
            ):
                exit_code = main(["--headless"])

            self.assertEqual(exit_code, 0)
        finally:
            restore_env(tmp_dir)

    def test_main_missing_config_returns_error(self) -> None:
        tmp_dir = prepare_env("cli_main_missing_config")
        try:
            with patch("logo2pdf.__main__._setup_logging"):
                exit_code = main(["--headless"])
            self.assertEqual(exit_code, 1)
        finally:
            restore_env(tmp_dir)


if __name__ == "__main__":
    unittest.main()
