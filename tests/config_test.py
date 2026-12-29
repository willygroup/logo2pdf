import unittest

from logo2pdf.config import Config
from tests.commons import create_config_file, prepare_env, restore_env


class TestConfigMethods(unittest.TestCase):
    """Testing Config."""

    def test_init(self) -> None:
        tmp_dir = prepare_env("config_init")
        config_file = tmp_dir / "config.json"
        create_config_file(config_file)
        try:
            config = Config(config_file)
            self.assertEqual(config.filename, config_file)
        finally:
            restore_env(tmp_dir)

    def test_load_data(self) -> None:
        tmp_dir = prepare_env("config_load_data")
        config_file = tmp_dir / "config.json"
        create_config_file(config_file)
        try:
            config = Config(config_file)
            res = config.load_config()
            self.assertTrue(res)
            self.assertEqual(config.config_logo_name, "willygroup")
            self.assertEqual(config.language, "auto")
        finally:
            restore_env(tmp_dir)

    def test_load_not_existent_file(self) -> None:
        tmp_dir = prepare_env("config_load_missing")
        config_file = tmp_dir / "missing.json"
        try:
            config = Config(config_file)
            self.assertFalse(config.load_config())
        finally:
            restore_env(tmp_dir)

    def test_load_bad_data(self) -> None:
        tmp_dir = prepare_env("config_load_bad_data")
        config_file = tmp_dir / "config.json"
        create_config_file(config_file, valid=False)
        try:
            config = Config(config_file)
            self.assertFalse(config.load_config())
        finally:
            restore_env(tmp_dir)

    def test_set_config(self) -> None:
        tmp_dir = prepare_env("config_set_config")
        config_file = tmp_dir / "anyfile.json"
        try:
            config = Config(config_file)
            res = config.set_config("new_logo", language="it_IT")
            self.assertTrue(res)
            self.assertEqual(config.config_logo_name, "new_logo")
            self.assertEqual(config.language, "it_IT")
        finally:
            restore_env(tmp_dir)

    def test_write_and_default_config(self) -> None:
        tmp_dir = prepare_env("config_write_config")
        config_file = tmp_dir / "config.json"
        try:
            config = Config(config_file)
            config.config_logo_name = "custom_logo"
            self.assertFalse(config_file.is_file())
            self.assertTrue(config.write_config())
            self.assertTrue(config_file.is_file())

            self.assertTrue(config.default())
            self.assertEqual(config.config_logo_name, "willygroup")
        finally:
            restore_env(tmp_dir)


if __name__ == "__main__":
    unittest.main()
