from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QMimeData, QMimeDatabase, Qt, QUrl
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class DropArea(QWidget):
    def __init__(self, text: str, mimetype: str = "image") -> None:
        super().__init__()
        self.action: Callable[[list[QUrl]], None] | None = None
        if mimetype == "image":
            self.mimetypes = ["image/png", "image/jpg", "image/jpeg"]
        else:
            self.mimetypes = ["application/pdf"]

        layout = QVBoxLayout()
        self.background = QLabel(text)
        self.background.setStyleSheet("border: 2px solid black;")
        self.background.setScaledContents(True)

        layout.addWidget(self.background)
        self.setLayout(layout)
        self.setAcceptDrops(True)

    def set_background_image(self, image_filename: str | Path) -> tuple[int, int] | None:
        """Set the background image of the drop area and return its pixel size."""
        self.background.setText("")
        pixmap = QPixmap(str(image_filename))
        if not pixmap.isNull():
            self.background.setPixmap(pixmap)
            return (pixmap.width(), pixmap.height())
        return None

    def set_size(self, width: int, height: int) -> None:
        self.setFixedSize(width, height)

    def set_background_color(self, color: str) -> None:
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(f"background-color: {color};")

    def find_type(self, mimedata: QMimeData) -> list[QUrl]:
        urls: list[QUrl] = []
        db = QMimeDatabase()
        for url in mimedata.urls():
            mimetype = db.mimeTypeForUrl(url)
            if mimetype.name() in self.mimetypes:
                urls.append(url)
        return urls

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:  # noqa: N802
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event: QDropEvent) -> None:  # noqa: N802
        urls = self.find_type(event.mimeData())
        if urls and self.action:
            event.accept()
            self.action(urls)
            return
        event.ignore()

    def set_action(self, action: Callable[[list[QUrl]], None]) -> None:
        self.action = action
