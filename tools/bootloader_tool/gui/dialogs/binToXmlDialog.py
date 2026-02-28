from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QMessageBox
)
from PySide6.QtCore import Qt
import os
import sys

from src.bin2xml import create_firmware_xml

LABEL_SIZE = 100


class BinToXmlWidget(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Bin2FW Converter")
        self.resize(500, 200)
        self._setup_ui()

    def _setup_ui(self):
        self.setFixedSize(500, 200)

        main_layout = QVBoxLayout(self)

        # --- Input BIN file ---
        bin_layout = QHBoxLayout()
        self.bin_label = QLabel("Source (.bin):")
        self.bin_label.setFixedWidth(LABEL_SIZE)
        self.bin_path_edit = QLineEdit()
        self.bin_browse_btn = QPushButton("Browse…")
        self.bin_browse_btn.clicked.connect(self._browse_bin_file)
        bin_layout.addWidget(self.bin_label)
        bin_layout.addWidget(self.bin_path_edit)
        bin_layout.addWidget(self.bin_browse_btn)
        main_layout.addLayout(bin_layout)

        # --- Output XML file ---
        xml_layout = QHBoxLayout()
        self.xml_label = QLabel("Destination (.fw):")
        self.xml_label.setFixedWidth(LABEL_SIZE)
        self.xml_path_edit = QLineEdit()
        self.xml_browse_btn = QPushButton("Browse…")
        self.xml_browse_btn.clicked.connect(self._browse_xml_file)
        xml_layout.addWidget(self.xml_label)
        xml_layout.addWidget(self.xml_path_edit)
        xml_layout.addWidget(self.xml_browse_btn)
        main_layout.addLayout(xml_layout)

        # --- Status label ---
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.status_label)

        # --- Buttons ---
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        self.generate_btn = QPushButton("Generate")
        self.cancel_btn = QPushButton("Cancel")
        self.generate_btn.clicked.connect(self._on_generate)
        self.cancel_btn.clicked.connect(self.close)
        buttons_layout.addWidget(self.generate_btn)
        buttons_layout.addWidget(self.cancel_btn)
        main_layout.addLayout(buttons_layout)

    # ------------------- FILE SELECTION -------------------
    def _browse_bin_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select binary file", "", "Binary files (*.bin);;All files (*)"
        )
        if file_path:
            self.bin_path_edit.setText(file_path)
            # auto-generate .fw path
            xml_path = os.path.splitext(file_path)[0] + ".fw"
            self.xml_path_edit.setText(xml_path)

    def _browse_xml_file(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Select destination FW file", "", "FW files (*.fw);;All files (*)"
        )
        if file_path:
            self.xml_path_edit.setText(file_path)

    # ------------------- GENERATION -------------------
    def _on_generate(self):
        bin_path = self.bin_path_edit.text().strip()
        xml_path = self.xml_path_edit.text().strip()

        if not os.path.isfile(bin_path):
            self._show_error("Invalid or missing source file.")
            return
        if not xml_path:
            self._show_error("Destination path not specified.")
            return

        try:
            create_firmware_xml(bin_path, xml_path)
            self._show_success("Operation successfull!")
        except Exception as e:
            self._show_error(f"Error: {str(e)}")

    # ------------------- STATUS / UI HELPERS -------------------
    def _show_success(self, message: str):
        self.status_label.setStyleSheet("color: green;")
        self.status_label.setText(message)

    def _show_error(self, message: str):
        self.status_label.setStyleSheet("color: red;")
        self.status_label.setText(message)
        QMessageBox.warning(self, "Error", message)
