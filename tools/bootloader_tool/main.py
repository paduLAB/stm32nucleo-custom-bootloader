import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
import os

from src.controller import AppController



if __name__ == "__main__":
    app = QApplication(sys.argv) 
    controller = AppController(app) 

    icon_path = "./resources/icons/bootIt_uc.ico"

    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))  
    else:
        print(f"ERROR: Icon not found at address: {os.path.abspath(icon_path)}")


    controller.run()


