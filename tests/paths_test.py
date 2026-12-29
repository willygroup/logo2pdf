import unittest

from logo2pdf.paths import Paths
from tests.commons import prepare_env, restore_env


class TestPathsMethods(unittest.TestCase):
    """Testing Paths."""

    def test_init(self) -> None:
        tmp_dir = prepare_env("paths_init")
        try:
            Paths.init(tmp_dir)
            self.assertEqual(Paths.base, tmp_dir)
        finally:
            restore_env(tmp_dir)

    def test_subpaths(self) -> None:
        tmp_dir = prepare_env("paths_subpaths")
        try:
            Paths.init(tmp_dir)
            self.assertEqual(Paths.image("image.png"), tmp_dir / "files" / "images" / "image.png")
            self.assertEqual(Paths.locale("file"), tmp_dir / "files" / "locale" / "file")
            self.assertEqual(Paths.file("file"), tmp_dir / "files" / "file")
            self.assertEqual(Paths.logo("logo.png"), tmp_dir / "files" / "logos" / "logo.png")
            self.assertEqual(Paths.out("file"), tmp_dir / "output" / "file")
        finally:
            restore_env(tmp_dir)


if __name__ == "__main__":
    unittest.main()
