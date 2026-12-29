"""Package metadata and localization setup for logo2pdf."""

import gettext
import json
import locale
import sys
from importlib.metadata import PackageNotFoundError, metadata

if sys.version_info >= (3, 11):
    import tomllib as tomli
else:
    import tomli  # type: ignore[import-not-found]

from .paths import Paths

_PYPROJECT_PATH = Paths.base / "pyproject.toml"

if _PYPROJECT_PATH.is_file():
    with _PYPROJECT_PATH.open("rb") as proj_file:
        _METADATA = tomli.load(proj_file)
        __package_name__: str = _METADATA["project"]["name"]
        __version__: str = _METADATA["project"]["version"]
        __author_name__: str = _METADATA["project"]["authors"][0]["name"]
        __author_email__: str = _METADATA["project"]["authors"][0]["email"]
        __githash__: str = _METADATA.get("tool", {}).get("logo2pdf", {}).get("githash", "LOCAL")
else:
    try:
        _PKG_META = metadata(__name__).json
        __package_name__ = str(_PKG_META.get("name", __name__))
        __version__ = str(_PKG_META.get("version", "0.3.0"))
        __author_name__ = str(_PKG_META.get("author", "Daniele Forti"))
        __author_email__ = str(_PKG_META.get("author_email", "willygroup@gmail.com"))
    except PackageNotFoundError:
        __package_name__ = __name__
        __version__ = "0.3.0"
        __author_name__ = "Daniele Forti"
        __author_email__ = "willygroup@gmail.com"
    __githash__ = "INSTALLED"


def _resolve_locale() -> str:
    config_path = Paths.file("config.json")
    configured_lang = "auto"
    if config_path.is_file():
        try:
            data = json.loads(config_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                configured_lang = str(data.get("language", "auto"))
        except (OSError, json.JSONDecodeError):
            configured_lang = "auto"

    if configured_lang in ("it_IT", "en_US"):
        return configured_lang

    current_locale, _encoding = locale.getlocale()
    if current_locale in ("Italian_Italy", "it_IT"):
        return "it_IT"
    return "en_US"


CURRENT_LOCALE = _resolve_locale()
dictionary = gettext.translation("messages", str(Paths.locales), [CURRENT_LOCALE], fallback=True)
dictionary.install()
_ = dictionary.gettext
