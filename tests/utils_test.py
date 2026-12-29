import unittest
from pathlib import Path
from unittest.mock import patch

from logo2pdf.paths import Paths
from logo2pdf.utils import create_environment, open_directory
from tests.commons import create_logo_file, create_pdf_file, prepare_env, restore_env


class TestUtilsMethods(unittest.TestCase):
    """Testing utils module."""

    def test_create_environment_success(self) -> None:
        tmp_dir = prepare_env("utils_create_env_ok")
        try:
            Paths.logos.mkdir(parents=True, exist_ok=True)
            create_logo_file(Paths.logo("willygroup.pdf"))

            create_environment("willygroup")

            self.assertTrue(Paths.files.is_dir())
            self.assertTrue(Paths.logos.is_dir())
            self.assertTrue(Paths.out("nologo").is_dir())
            self.assertTrue(Paths.out("logo").is_dir())
        finally:
            restore_env(tmp_dir)

    def test_create_environment_missing_logo(self) -> None:
        tmp_dir = prepare_env("utils_create_env_missing")
        try:
            with self.assertRaises(FileNotFoundError):
                create_environment("missing_logo")
        finally:
            restore_env(tmp_dir)

    def test_create_environment_invalid_logo(self) -> None:
        tmp_dir = prepare_env("utils_create_env_invalid")
        try:
            Paths.logos.mkdir(parents=True, exist_ok=True)
            create_pdf_file(Paths.logo("broken.pdf"), valid=False)

            with self.assertRaises(ValueError):
                create_environment("broken")
        finally:
            restore_env(tmp_dir)

    def test_open_directory_platforms(self) -> None:
        target = Path("/tmp/dummy_dir")

        with (
            patch("logo2pdf.utils.platform.system", return_value="Linux"),
            patch("logo2pdf.utils.subprocess.Popen") as mock_popen,
        ):
            self.assertTrue(open_directory(target))
            mock_popen.assert_called_once_with(["xdg-open", str(target)])

        with (
            patch("logo2pdf.utils.platform.system", return_value="Darwin"),
            patch("logo2pdf.utils.subprocess.Popen") as mock_popen,
        ):
            self.assertTrue(open_directory(target))
            mock_popen.assert_called_once_with(["open", str(target)])

        with patch("logo2pdf.utils.platform.system", return_value="UnsupportedOS"):
            self.assertFalse(open_directory(target))

    def test_open_directory_os_error(self) -> None:
        target = Path("/tmp/dummy_dir")
        with (
            patch("logo2pdf.utils.platform.system", return_value="Linux"),
            patch("logo2pdf.utils.subprocess.Popen", side_effect=OSError("boom")),
        ):
            self.assertFalse(open_directory(target))


if __name__ == "__main__":
    unittest.main()
