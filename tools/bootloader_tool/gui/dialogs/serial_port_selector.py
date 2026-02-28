import sys
import serial.tools.list_ports

from PySide6.QtWidgets import QApplication, QDialog, QVBoxLayout, QHBoxLayout, QComboBox, QPushButton, QLabel, QLineEdit
from PySide6.QtCore import Qt

PARITY_MAP = {
    "None": serial.PARITY_NONE,
    "Even": serial.PARITY_EVEN,
    "Odd":  serial.PARITY_ODD
}

class SerialPortSelector(QDialog):
    def __init__(self,port_selected_callback=None):
        super().__init__()

        self.setWindowTitle("Port Settings")
        
        self.layout = QVBoxLayout()

        # Serial Port
        self.port_layoutH = QHBoxLayout()
        self.port_label = QLabel("Select COM:")
        self.port_layoutH.addWidget(self.port_label)
        self.port_combo_box = QComboBox()
        self.refresh_ports()
        self.port_layoutH.addWidget(self.port_combo_box)
        self.layout.addLayout(self.port_layoutH)

        # Baudrate
        self.baudrate_layoutH = QHBoxLayout()
        self.baudrate_label = QLabel("Baudrate:")
        self.baudrate_layoutH.addWidget(self.baudrate_label)
        self.baudrate_combo_box = QComboBox()
        self.baudrate_combo_box.addItems(["9600", "19200", "38400", "57600", "115200"])
        self.baudrate_combo_box.setCurrentIndex(4)
        self.baudrate_layoutH.addWidget(self.baudrate_combo_box)
        self.layout.addLayout(self.baudrate_layoutH)

        # Parity
        self.parity_layoutH = QHBoxLayout()
        self.parity_label = QLabel("Parity:")
        self.parity_layoutH.addWidget(self.parity_label)
        self.parity_combo_box = QComboBox()
        self.parity_combo_box.addItems(["None", "Even", "Odd"])
        self.parity_combo_box.setCurrentIndex(0)
        self.parity_layoutH.addWidget(self.parity_combo_box)
        self.layout.addLayout(self.parity_layoutH)

        # Buttons
        self.buttons_layoutH = QHBoxLayout()

        self.refresh_button = QPushButton("Refresh Ports")
        self.refresh_button.clicked.connect(self.refresh_ports)
        self.buttons_layoutH.addWidget(self.refresh_button)

        self.select_button = QPushButton("Apply")
        self.select_button.clicked.connect(self.select_port)
        self.buttons_layoutH.addWidget(self.select_button)
        self.layout.addLayout(self.buttons_layoutH)

        #Apply Layout and launch
        self.setLayout(self.layout)
        self.selected_port = None
        self.port_selected_callback = port_selected_callback
        self.setFixedSize(300, 200)

    def refresh_ports(self):
        self.port_combo_box.clear()
        ports = serial.tools.list_ports.comports()
        for i, port in enumerate(ports):
            self.port_combo_box.addItem(port.device, port.device)
            full_info = f"Port: {port.device}\nDescription: {port.description}"
            self.port_combo_box.setItemData(i, full_info, Qt.ToolTipRole)

    def select_port(self):
        self.selected_port = self.port_combo_box.currentData()
        self.selected_baudrate = int(self.baudrate_combo_box.currentText())
        self.selected_parity_text = self.parity_combo_box.currentText()
        self.selected_parity = PARITY_MAP[self.selected_parity_text]
        
        if self.port_selected_callback:
            self.port_selected_callback(self.selected_port, self.selected_baudrate, self.selected_parity)

        self.close()