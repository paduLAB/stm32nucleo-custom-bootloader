# src/controller.py
from gui.main_window import MainWindow
from gui.dialogs.serial_port_selector import SerialPortSelector
from gui.dialogs.binToXmlDialog import BinToXmlWidget

from PySide6.QtWidgets import QFileDialog
from src.comm import SerialManager, split_bytes_in_chunks, setNewFwLen
from src.bin2xml import extract_firmware_bin
from gui.dialogs.about import aboutDialog



class AppController:
    def __init__(self, app):
        self.app = app
        self.serial_manager = SerialManager('COM5', 115200)
        self.window = MainWindow()  # qui si crea la MainWindow
        self.window.ui.actionPort.triggered.connect(self.open_serial_dialog)
        self.window.ui.action_fw_generator.triggered.connect(self.open_bin2xml)
        self.window.ui.btn_connect.clicked.connect(self.serial_manager.keepAlive_start)
        self.window.ui.btn_launch.clicked.connect(self.serial_manager.sendLaunch)
        self.window.ui.btn_erase.clicked.connect(self.serial_manager.sendAppErase)
        self.window.ui.btn_flash.clicked.connect(self.serial_manager.start_bootloader_sequence)
        self.window.ui.btn_browse.clicked.connect(self.open_file_dialog)
        self.window.ui.btn_clear.clicked.connect(self.window.ui.logText.clear)
        self.window.ui.actionAbout.triggered.connect(self.open_about)
        self.serial_manager.log_signal.connect(self.window.ui.logText.appendPlainText)
        self.serial_manager.comm_status_signal.connect(self.window.serial_status_label.setText)
        self.serial_manager.bl_version_signal.connect(self.window.ui.label_5.setText)
        self.serial_manager.app_version_signal.connect(self.window.ui.label_6.setText)
        self.serial_manager.ledStatus_signal.connect(self.window.ui.status_led.setStyleSheet)
        

    def open_file_dialog(self):
        fileName, _ = QFileDialog.getOpenFileName(None, "Open File", "C:/_projects/st/bl/GPIO_IOToggle/STM32CubeIDE/Debug", "Firmware Packet (*.fw)")
        self.window.ui.line_browse.setText(fileName)
        bin = extract_firmware_bin(fileName)
        setNewFwLen(len(bin))
        split_bytes_in_chunks(bin)
        
    def open_serial_dialog(self):
        dialog = SerialPortSelector(port_selected_callback = self.serial_manager.on_port_selected)
        dialog.exec()  # modale

    def open_bin2xml(self):
        dialog = BinToXmlWidget()
        dialog.exec()  # modale

    def open_about(self):
        dialog = aboutDialog()
        dialog.exec()
        

    def run(self):
        self.window.ui.show()
        self.app.exec()