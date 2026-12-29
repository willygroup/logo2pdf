import json
import logging
from pathlib import Path
from typing import Any

from logo2pdf.paths import Paths

logger = logging.getLogger(__name__)


class LogoMetadata:
    def __init__(self, name: str) -> None:
        self.file_path: Path = Paths.logo(f"{name}.json")
        self.data: dict[str, Any] = {
            "name": name,
            "pdf_hash": "",
            "image": {
                "aspect_ratio": False,
                "width": 40,
                "height": 40,
                "pos_x": 10,
                "pos_y": 10,
            },
        }

    def load_metadata(self) -> bool:
        try:
            with self.file_path.open("r", encoding="utf-8") as file_obj:
                loaded = json.load(file_obj)
            if not isinstance(loaded, dict):
                return False
            self.data = loaded
            return True
        except (OSError, json.JSONDecodeError) as exc:
            logger.debug("Unable to load metadata from %s: %s", self.file_path, exc)
            return False

    def store_metadata(self) -> bool:
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            with self.file_path.open("w", encoding="utf-8") as outfile:
                json.dump(self.data, outfile, indent=4)
            return True
        except OSError as exc:
            logger.error("Unable to store metadata to %s: %s", self.file_path, exc)
            return False

    def set_name(self, name: str) -> None:
        if "name" in self.data:
            self.data["name"] = name

    def set_hash(self, pdf_hash: str) -> None:
        if "pdf_hash" in self.data:
            self.data["pdf_hash"] = pdf_hash

    def set_image_size(self, aspect_ratio: bool, width: int, height: int) -> None:
        image_cfg = self.data.get("image")
        if isinstance(image_cfg, dict):
            image_cfg["aspect_ratio"] = aspect_ratio
            image_cfg["width"] = width
            image_cfg["height"] = height

    def set_image_position(self, x: int, y: int) -> None:
        image_cfg = self.data.get("image")
        if isinstance(image_cfg, dict):
            image_cfg["pos_x"] = x
            image_cfg["pos_y"] = y
