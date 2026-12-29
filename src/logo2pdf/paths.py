import sys
from pathlib import Path


class Paths:
    if getattr(sys, "frozen", False):
        base: Path = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    else:
        base: Path = Path(__file__).resolve().parents[2]

    files: Path = base / "files"
    images: Path = files / "images"
    locales: Path = files / "locale"
    logos: Path = files / "logos"
    outputs: Path = base / "output"

    @classmethod
    def init(cls, directory: str | Path) -> None:
        cls.base = Path(directory)
        cls.files = cls.base / "files"
        cls.images = cls.files / "images"
        cls.locales = cls.files / "locale"
        cls.logos = cls.files / "logos"
        cls.outputs = cls.base / "output"

    @classmethod
    def image(cls, filename: str) -> Path:
        return cls.images / filename

    @classmethod
    def locale(cls, filename: str) -> Path:
        return cls.locales / filename

    @classmethod
    def file(cls, filename: str) -> Path:
        return cls.files / filename

    @classmethod
    def logo(cls, filename: str) -> Path:
        return cls.logos / filename

    @classmethod
    def out(cls, filename: str) -> Path:
        return cls.outputs / filename
