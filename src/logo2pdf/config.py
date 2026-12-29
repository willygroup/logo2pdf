import json
import logging
from pathlib import Path

from logo2pdf.paths import Paths

logger = logging.getLogger(__name__)


class Config:
    def __init__(self, filename: str | Path | None = None) -> None:
        self.filename: Path = Path(filename) if filename else Paths.file("config.json")
        self.language: str = "auto"
        self.config_logo_name: str = "willygroup"

    def load_config(self) -> bool:
        try:
            with self.filename.open(encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, dict) or "logo_name" not in data:
                return False
            self.config_logo_name = str(data["logo_name"])
            self.language = str(data.get("language", "auto"))
        except (OSError, json.JSONDecodeError, TypeError) as exc:
            logger.error("Error reading config file %s: %s", self.filename, exc)
            return False
        return True

    def set_config(self, logo_name: str, language: str | None = None) -> bool:
        self.config_logo_name = logo_name
        if language is not None:
            self.language = language
        return self.write_config()

    def default(self) -> bool:
        self.language = "auto"
        self.config_logo_name = "willygroup"
        return self.write_config()

    def write_config(self) -> bool:
        payload = {
            "language": self.language,
            "logo_name": self.config_logo_name,
        }
        try:
            self.filename.parent.mkdir(parents=True, exist_ok=True)
            with self.filename.open("w", encoding="utf-8") as configfile:
                json.dump(payload, configfile, indent=4)
        except OSError as exc:
            logger.error("Error writing config file %s: %s", self.filename, exc)
            return False
        return True
