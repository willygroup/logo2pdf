import json
import unittest

from logo2pdf.logo_metadata import LogoMetadata
from logo2pdf.paths import Paths
from tests.commons import create_directory, create_metadata_file, prepare_env, restore_env


class TestLogoMetadataMethods(unittest.TestCase):
    """Testing LogoMetadata."""

    def test_init(self) -> None:
        logo_name = "xxx"
        tmp_dir = prepare_env("logo_metadata_init")
        try:
            logo_metadata = LogoMetadata(logo_name)
            self.assertEqual(
                logo_metadata.file_path,
                tmp_dir / "files" / "logos" / f"{logo_name}.json",
            )
        finally:
            restore_env(tmp_dir)

    def test_load_metadata_not_existent(self) -> None:
        tmp_dir = prepare_env("logo_metadata_missing")
        try:
            logo_metadata = LogoMetadata("xxx")
            self.assertFalse(logo_metadata.load_metadata())
        finally:
            restore_env(tmp_dir)

    def test_load_metadata_invalid_json(self) -> None:
        tmp_dir = prepare_env("logo_metadata_invalid")
        logo_name = "xxx"
        create_directory(Paths.logos)
        create_metadata_file(Paths.logo(f"{logo_name}.json"), valid=False)
        try:
            logo_metadata = LogoMetadata(logo_name)
            self.assertFalse(logo_metadata.load_metadata())
        finally:
            restore_env(tmp_dir)

    def test_load_metadata_valid_json(self) -> None:
        tmp_dir = prepare_env("logo_metadata_valid")
        logo_name = "xxx"
        create_directory(Paths.logos)
        create_metadata_file(Paths.logo(f"{logo_name}.json"), valid=True)
        try:
            logo_metadata = LogoMetadata(logo_name)
            self.assertTrue(logo_metadata.load_metadata())
            self.assertIsInstance(logo_metadata.data, dict)
            self.assertEqual(logo_metadata.data["name"], "hello")
        finally:
            restore_env(tmp_dir)

    def test_store_metadata_and_setters(self) -> None:
        tmp_dir = prepare_env("logo_metadata_store")
        logo_name = "store"
        create_directory(Paths.logos)
        create_metadata_file(Paths.logo(f"{logo_name}.json"), valid=True)
        try:
            logo_metadata = LogoMetadata(logo_name)
            self.assertTrue(logo_metadata.load_metadata())

            logo_metadata.set_name("new_name")
            logo_metadata.set_hash("new_hash")
            logo_metadata.set_image_size(False, 250, 150)
            logo_metadata.set_image_position(25, 15)

            self.assertTrue(logo_metadata.store_metadata())
            json_struct = json.loads(Paths.logo(f"{logo_name}.json").read_text(encoding="utf-8"))
            self.assertEqual(json_struct["name"], "new_name")
            self.assertEqual(json_struct["pdf_hash"], "new_hash")
            self.assertEqual(json_struct["image"]["aspect_ratio"], False)
            self.assertEqual(json_struct["image"]["width"], 250)
            self.assertEqual(json_struct["image"]["height"], 150)
            self.assertEqual(json_struct["image"]["pos_x"], 25)
            self.assertEqual(json_struct["image"]["pos_y"], 15)
        finally:
            restore_env(tmp_dir)


if __name__ == "__main__":
    unittest.main()
