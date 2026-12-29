import logging
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QCheckBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from logo2pdf import (
    _,
    __author_email__,
    __author_name__,
    __githash__,
    __package_name__,
    __version__,
)
from logo2pdf.config import Config
from logo2pdf.gui.drop_area import DropArea
from logo2pdf.logo_metadata import LogoMetadata
from logo2pdf.paths import Paths
from logo2pdf.pdf_creator import PdfCreator
from logo2pdf.pdf_logo_creator import PdfLogoCreator, Point
from logo2pdf.utils import open_directory

logger = logging.getLogger(__name__)


@dataclass
class LogoFormValues:
    name: str
    aspect_ratio: bool
    width: str
    height: str
    pos_x: str
    pos_y: str


@dataclass
class LogoSettings:
    name: QLineEdit = field(default_factory=QLineEdit)
    aspect_ratio: QCheckBox = field(default_factory=QCheckBox)
    width: QLineEdit = field(default_factory=QLineEdit)
    height: QLineEdit = field(default_factory=QLineEdit)
    default: QPushButton = field(default_factory=QPushButton)
    original_aspect_ratio: float = 1.0
    pos_x: QLineEdit = field(default_factory=QLineEdit)
    pos_y: QLineEdit = field(default_factory=QLineEdit)


class MainWindow(QMainWindow):
    def __init__(self, config: Config) -> None:
        super().__init__()

        self.config = config
        self.logo_image: Path | None = None
        self._pending_default_mode = False

        self.setWindowTitle(__package_name__)
        self.set_icon()
        self.create_menu()
        self.my_status = self.create_status_bar()

        main_layout = QHBoxLayout()

        self.pdf_drop_area = DropArea(_("Drag pdf files here!"), "pdf")
        self.pdf_drop_area.background.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pdf_drop_area.set_size(300, 300)
        self.pdf_drop_area.set_background_color("lightgrey")
        self.pdf_drop_area.set_action(self.add_logo)
        main_layout.addWidget(self.pdf_drop_area)

        right_layout = QVBoxLayout()
        label = QLabel("<i>" + _("Drag a logo (png) into the box below!") + "</i>")
        label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        right_layout.addWidget(label)

        self.logo_drop_area = DropArea(_("Drag a logo here"), "image")
        self.logo_drop_area.set_size(100, 100)
        self.logo_drop_area.set_background_color("lightgrey")
        self.logo_drop_area.setStyleSheet("border: 2px solid darkgrey;")
        self.logo_drop_area.set_action(self.logo_action)

        right_layout.addWidget(self.logo_drop_area)
        right_layout.setAlignment(self.logo_drop_area, Qt.AlignmentFlag.AlignHCenter)

        self.logo_settings = LogoSettings()
        self.logo_settings.default = QPushButton(_("Create PDF"))
        self.logo_settings.default.clicked.connect(self._on_primary_button_clicked)
        right_layout.addWidget(self.logo_settings.default)

        self.logo_show_pdf = QPushButton(_("Show PDF Logo"))
        self.logo_show_pdf.clicked.connect(self.show_pdf_logo)
        self.logo_show_pdf.setEnabled(False)
        right_layout.addWidget(self.logo_show_pdf)

        logo_settings_area = QGridLayout()
        self.set_settings_area(logo_settings_area)
        self.set_default_logo()

        right_layout.addLayout(logo_settings_area)
        main_layout.addLayout(right_layout)

        main_widget = QWidget(self)
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

    def _on_primary_button_clicked(self) -> None:
        if self._pending_default_mode:
            self.set_default_logo(self.logo_image, self.logo_settings.name.text().strip())
        else:
            self.create_logo_pdf()

    def set_settings_area(self, logo_settings_area: QGridLayout) -> None:
        logo_settings_area.addWidget(QLabel(_("Name:")), 0, 0)
        logo_settings_area.addWidget(self.logo_settings.name, 0, 1)

        logo_settings_area.addWidget(QLabel(_("Keep Aspect Ratio:")), 1, 0)
        logo_settings_area.addWidget(self.logo_settings.aspect_ratio, 1, 1)

        logo_settings_area.addWidget(QLabel(_("Width:")), 2, 0)
        self.logo_settings.width.textEdited.connect(lambda: self.calculate_aspect_ratio("width"))
        logo_settings_area.addWidget(self.logo_settings.width, 2, 1)
        logo_settings_area.addWidget(QLabel("[mm]"), 2, 2)

        logo_settings_area.addWidget(QLabel(_("Height:")), 3, 0)
        self.logo_settings.height.textEdited.connect(lambda: self.calculate_aspect_ratio("height"))
        logo_settings_area.addWidget(self.logo_settings.height, 3, 1)
        logo_settings_area.addWidget(QLabel("[mm]"), 3, 2)

        logo_settings_area.addWidget(QLabel(_("Pos. X:")), 4, 0)
        logo_settings_area.addWidget(self.logo_settings.pos_x, 4, 1)
        logo_settings_area.addWidget(QLabel("[mm]"), 4, 2)

        logo_settings_area.addWidget(QLabel(_("Pos. Y:")), 5, 0)
        logo_settings_area.addWidget(self.logo_settings.pos_y, 5, 1)
        logo_settings_area.addWidget(QLabel("[mm]"), 5, 2)

    def calculate_aspect_ratio(self, caller: str) -> None:
        if not self.logo_settings.aspect_ratio.isChecked():
            return
        ratio = self.logo_settings.original_aspect_ratio
        if ratio <= 0:
            return
        try:
            if caller == "height":
                height = int(self.logo_settings.height.text())
                width = max(1, round(height * ratio))
                self.logo_settings.width.setText(f"{width:d}")
            elif caller == "width":
                width = int(self.logo_settings.width.text())
                height = max(1, round(width / ratio))
                self.logo_settings.height.setText(f"{height:d}")
        except ValueError:
            return

    def show_pdf_logo(self) -> None:
        open_directory(Paths.logos)

    def create_logo_pdf(self) -> None:
        """Create a watermark PDF from the dropped image with the specified settings."""
        logo_name = self.logo_settings.name.text().strip()
        if not logo_name or self.logo_image is None:
            QMessageBox.warning(
                self,
                _("Error"),
                _("Failed to create logo PDF. Check image file and numeric values."),
            )
            return

        try:
            width = int(self.logo_settings.width.text())
            height = int(self.logo_settings.height.text())
            pos_x = float(self.logo_settings.pos_x.text())
            pos_y = float(self.logo_settings.pos_y.text())
        except ValueError:
            QMessageBox.warning(
                self,
                _("Error"),
                _("Failed to create logo PDF. Check image file and numeric values."),
            )
            return

        output_file = Paths.logo(f"{logo_name}.pdf")
        logo = PdfLogoCreator.create_pdf_logo_creator(
            self.logo_image,
            output_file,
            Point(width, height),
            Point(pos_x, pos_y),
        )

        if logo is None:
            QMessageBox.warning(
                self,
                _("Error"),
                _("Failed to create logo PDF. Check image file and numeric values."),
            )
            return

        self.enable_logo_settings(False)
        self._pending_default_mode = True
        self.logo_settings.default.setText(_("Set as Default"))
        self.logo_settings.default.setEnabled(True)
        self.logo_show_pdf.setEnabled(True)

    def set_logo_settings(self, btn_text: str, values: LogoFormValues) -> None:
        self._pending_default_mode = False
        self.logo_settings.default.setText(btn_text)
        self.logo_settings.name.setText(values.name)
        self.logo_settings.aspect_ratio.setChecked(values.aspect_ratio)
        try:
            ratio = int(values.width) / max(1, int(values.height))
        except ValueError:
            ratio = 1.0
        self.logo_settings.original_aspect_ratio = ratio
        self.logo_settings.width.setText(values.width)
        self.logo_settings.height.setText(values.height)
        self.logo_settings.pos_x.setText(values.pos_x)
        self.logo_settings.pos_y.setText(values.pos_y)

    def set_logo_settings_from_image(self, name: str, width: int, height: int) -> None:
        d_width = 40
        ratio = width / max(1, height)
        d_height = max(1, round(d_width / ratio))
        self.set_logo_settings(
            _("Create PDF"),
            LogoFormValues(
                name=name,
                aspect_ratio=False,
                width=str(d_width),
                height=str(d_height),
                pos_x="10",
                pos_y="10",
            ),
        )
        self.logo_settings.original_aspect_ratio = ratio

    def enable_logo_settings(self, status: bool) -> None:
        self.logo_settings.default.setDisabled(not status)
        self.logo_settings.name.setDisabled(not status)
        self.logo_settings.aspect_ratio.setDisabled(not status)
        self.logo_settings.width.setDisabled(not status)
        self.logo_settings.height.setDisabled(not status)
        self.logo_settings.pos_x.setDisabled(not status)
        self.logo_settings.pos_y.setDisabled(not status)

    def add_logo(self, input_files: list[QUrl]) -> None:
        """Apply the active watermark logo to the dropped PDF files."""
        logo_file = Paths.logo(f"{self.config.config_logo_name}.pdf")
        pdf_creator = PdfCreator(logo_file)
        file_list: list[str | Path] = [file_url.toLocalFile() for file_url in input_files]
        pdf_creator.set_file_list(file_list)

        processed_files = pdf_creator.process_files()
        if processed_files > 0:
            self.my_status.showMessage(_("Processed {} file(s)").format(processed_files))
            open_directory(Paths.out("logo"))
        else:
            self.my_status.showMessage(_("No file processed"))

    def logo_action(self, urls: list[QUrl]) -> None:
        """Load the dropped logo image into the preview and unlock settings."""
        image_path = Path(urls[0].toLocalFile())
        res = self.logo_drop_area.set_background_image(image_path)
        width, height = res if res else (40, 40)
        self.logo_image = image_path
        self.set_logo_settings_from_image(image_path.stem, width, height)
        self.enable_logo_settings(True)

    def set_default_logo(
        self,
        image_logo_path: Path | None = None,
        new_default_logo: str | None = None,
    ) -> None:
        """Load or persist the active default logo and its JSON metadata."""
        active_name = new_default_logo or self.config.config_logo_name
        image_url = Paths.logo(f"{active_name}.png")

        if new_default_logo and image_logo_path is not None:
            try:
                shutil.copyfile(image_logo_path, image_url)
                self.config.set_config(new_default_logo)

                metadata = LogoMetadata(new_default_logo)
                metadata.set_name(new_default_logo)
                metadata.set_image_position(
                    int(float(self.logo_settings.pos_x.text())),
                    int(float(self.logo_settings.pos_y.text())),
                )
                metadata.set_image_size(
                    self.logo_settings.aspect_ratio.isChecked(),
                    int(self.logo_settings.width.text()),
                    int(self.logo_settings.height.text()),
                )
                if not metadata.store_metadata():
                    logger.error("Error storing metadata for %s", new_default_logo)
                self.my_status.showMessage(_("Default logo updated: {}").format(new_default_logo))
            except shutil.SameFileError:
                QMessageBox.warning(
                    self,
                    _("Warning"),
                    _("Cannot overwrite the currently loaded image with the same file."),
                )
                self.enable_logo_settings(True)
                self._pending_default_mode = False
                self.logo_settings.default.setText(_("Create PDF"))
                self.logo_settings.default.setEnabled(False)
                return
            except OSError as exc:
                logger.error("Error saving default logo: %s", exc)
                return

            self.logo_show_pdf.setEnabled(False)

        res = self.logo_drop_area.set_background_image(image_url)
        width, height = res if res else (50, 50)
        self.logo_image = image_url

        metadata = LogoMetadata(active_name)
        if metadata.load_metadata() and isinstance(metadata.data.get("image"), dict):
            img = metadata.data["image"]
            self.set_logo_settings(
                _("Create PDF"),
                LogoFormValues(
                    name=active_name,
                    aspect_ratio=bool(img.get("aspect_ratio", False)),
                    width=str(img.get("width", 40)),
                    height=str(img.get("height", 40)),
                    pos_x=str(img.get("pos_x", 10)),
                    pos_y=str(img.get("pos_y", 10)),
                ),
            )
            self.logo_settings.original_aspect_ratio = width / max(1, height)
        else:
            self.set_logo_settings_from_image(active_name, width, height)

        self.enable_logo_settings(False)

    def create_menu(self) -> None:
        main_menu = self.menuBar()
        file_menu = main_menu.addMenu(_("File"))
        settings_menu = main_menu.addMenu(_("Settings"))
        help_menu = main_menu.addMenu(_("Help"))

        exit_action = QAction(QIcon(str(Paths.image("exit.png"))), _("Exit"), self)
        exit_action.setShortcut("Ctrl+X")
        exit_action.triggered.connect(self.exit_app)
        file_menu.addAction(exit_action)

        edit_settings = QAction(QIcon(str(Paths.image("settings.png"))), _("Edit"), self)
        edit_settings.setEnabled(False)
        settings_menu.addAction(edit_settings)

        about_action = QAction(QIcon(str(Paths.image("info.png"))), _("Info"), self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def exit_app(self) -> None:
        self.close()

    def show_about(self) -> None:
        logo_path = Paths.image("icon.ico")
        dlg = QMessageBox(self)
        dlg.setWindowTitle(_("About"))
        dlg.setText(
            f'<img src="{logo_path}" width="50" height="50">'
            f'<p style="text-align:center;"><big><b>{__package_name__}</b></big></p>'
            f'<p style="text-align:right;"><i>{_("version")}:</i> {__version__}<br/>'
            f"<i>{_('author')}:</i> {__author_name__} ({__author_email__})<br/>"
            f"<i>githash:</i> {__githash__}</p>"
        )
        dlg.show()

    def set_icon(self) -> None:
        app_icon = QIcon(str(Paths.image("icon.png")))
        self.setWindowIcon(app_icon)

    def create_status_bar(self) -> QStatusBar:
        status_bar = QStatusBar()
        status_bar.showMessage(_("Ready"))
        self.setStatusBar(status_bar)
        return status_bar
