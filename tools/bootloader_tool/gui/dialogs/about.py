import sys
from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, 
                             QLabel, QPushButton, QHBoxLayout)
from PySide6.QtCore import Qt

class aboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("about")
        self.setFixedSize(320, 180)

        layout = QVBoxLayout()

        title = QLabel("<h2>BootIt v1.0</h2>")
        title.setAlignment(Qt.AlignCenter)
        
        # Testo descrittivo
        description = QLabel(
            "Software created by PySide6.<br><br>"
            "Created by: <b>padulab</b><br>"
            "Website: <a href='http://www.padulab.it' style='color: #0078d7;'>www.padulab.it</a><br>"
            "Email: <a href='mailto:biagio.padula@gmail.com' style='color: #0078d7;'>biagio.padula@gmail.com</a><br>"
            "License: MIT"
        )

        description.setOpenExternalLinks(True)
        description.setTextInteractionFlags(Qt.TextBrowserInteraction)

        description.setAlignment(Qt.AlignCenter)

        closeBtn = QPushButton("Close")
        closeBtn.clicked.connect(self.accept)

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addSpacing(15) 
        layout.addWidget(closeBtn)

        self.setLayout(layout)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    dialog = aboutDialog()
    sys.exit(dialog.exec())