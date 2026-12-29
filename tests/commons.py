import shutil
import tempfile
from pathlib import Path

from logo2pdf.paths import Paths

TEST_DIRECTORY: Path = Path(__file__).resolve().parent


def create_file(filename: str | Path) -> None:
    Path(filename).write_text(f"file: {filename}", encoding="utf-8")


def create_pdf_file(dest_filename: str | Path, valid: bool = True) -> None:
    source_name = "nologo_file.pdf" if valid else "invalid.pdf"
    shutil.copyfile(TEST_DIRECTORY / "test_files" / source_name, dest_filename)


def create_config_file(dest_filename: str | Path, valid: bool = True) -> None:
    source_name = "config.json" if valid else "bad_config.json"
    shutil.copyfile(TEST_DIRECTORY / "test_files" / source_name, dest_filename)


def create_metadata_file(dest_filename: str | Path, valid: bool = True) -> None:
    source_name = "valid_metadata.json" if valid else "invalid_metadata.json"
    shutil.copyfile(TEST_DIRECTORY / "test_files" / source_name, dest_filename)


def create_logo_file(dest_filename: str | Path) -> None:
    shutil.copyfile(TEST_DIRECTORY / "test_files" / "logo.pdf", dest_filename)


def create_directory(pathname: str | Path) -> None:
    Path(pathname).mkdir(parents=True, exist_ok=True)


def prepare_env(suffix: str) -> Path:
    tmp_dir = Path(tempfile.mkdtemp(suffix=suffix, prefix="tmp_"))
    Paths.init(tmp_dir)
    return tmp_dir


def restore_env(directory: str | Path) -> None:
    shutil.rmtree(directory, ignore_errors=True)
