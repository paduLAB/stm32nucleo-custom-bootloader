from PySide6.QtWidgets import QMainWindow, QLabel
from PySide6 import QtUiTools, QtCore
from PySide6.QtCore import Qt


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        loader = QtUiTools.QUiLoader()
        ui_file = QtCore.QFile("gui/main_window.ui")
        if not ui_file.open(QtCore.QFile.ReadOnly):
            print("ERROR: UI file can't be opened!")
            return # Esci se il file non è disponibile
        
        self.ui = loader.load(ui_file)
        ui_file.close()

        self.ui.setFixedSize(970, 400)

        if self.ui is None:
            print("ERROR: QUiLoader can't load UI.")

        self.ui.setWindowTitle("BootIt")     

        self.serial_status_label = QLabel("Port: None")

        self.ui.statusbar.addPermanentWidget(self.serial_status_label)