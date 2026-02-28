# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_window.ui'
##
## Created by: Qt User Interface Compiler version 6.9.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QApplication, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QLineEdit, QMainWindow, QMenu,
    QMenuBar, QPlainTextEdit, QPushButton, QSizePolicy,
    QSpacerItem, QStatusBar, QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1015, 407)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(MainWindow.sizePolicy().hasHeightForWidth())
        MainWindow.setSizePolicy(sizePolicy)
        self.actionPort = QAction(MainWindow)
        self.actionPort.setObjectName(u"actionPort")
        self.action_fw_generator = QAction(MainWindow)
        self.action_fw_generator.setObjectName(u"action_fw_generator")
        self.actionAbout = QAction(MainWindow)
        self.actionAbout.setObjectName(u"actionAbout")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.horizontalLayoutWidget_3 = QWidget(self.centralwidget)
        self.horizontalLayoutWidget_3.setObjectName(u"horizontalLayoutWidget_3")
        self.horizontalLayoutWidget_3.setGeometry(QRect(30, 230, 251, 80))
        self.horizontalLayout_3 = QHBoxLayout(self.horizontalLayoutWidget_3)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.btn_erase = QPushButton(self.horizontalLayoutWidget_3)
        self.btn_erase.setObjectName(u"btn_erase")

        self.horizontalLayout_3.addWidget(self.btn_erase)

        self.btn_flash = QPushButton(self.horizontalLayoutWidget_3)
        self.btn_flash.setObjectName(u"btn_flash")

        self.horizontalLayout_3.addWidget(self.btn_flash)

        self.btn_launch = QPushButton(self.horizontalLayoutWidget_3)
        self.btn_launch.setObjectName(u"btn_launch")

        self.horizontalLayout_3.addWidget(self.btn_launch)

        self.verticalLayoutWidget = QWidget(self.centralwidget)
        self.verticalLayoutWidget.setObjectName(u"verticalLayoutWidget")
        self.verticalLayoutWidget.setGeometry(QRect(550, 20, 391, 281))
        self.verticalLayout = QVBoxLayout(self.verticalLayoutWidget)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.label_2 = QLabel(self.verticalLayoutWidget)
        self.label_2.setObjectName(u"label_2")

        self.verticalLayout.addWidget(self.label_2)

        self.logText = QPlainTextEdit(self.verticalLayoutWidget)
        self.logText.setObjectName(u"logText")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.logText.sizePolicy().hasHeightForWidth())
        self.logText.setSizePolicy(sizePolicy1)
        self.logText.setReadOnly(True)
        self.logText.setCenterOnScroll(False)

        self.verticalLayout.addWidget(self.logText)

        self.horizontalLayout_6 = QHBoxLayout()
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_6.addItem(self.horizontalSpacer)

        self.btn_clear = QPushButton(self.verticalLayoutWidget)
        self.btn_clear.setObjectName(u"btn_clear")

        self.horizontalLayout_6.addWidget(self.btn_clear)


        self.verticalLayout.addLayout(self.horizontalLayout_6)

        self.gridLayoutWidget = QWidget(self.centralwidget)
        self.gridLayoutWidget.setObjectName(u"gridLayoutWidget")
        self.gridLayoutWidget.setGeometry(QRect(30, 20, 210, 98))
        self.gridLayout = QGridLayout(self.gridLayoutWidget)
        self.gridLayout.setObjectName(u"gridLayout")
        self.gridLayout.setContentsMargins(0, 0, 0, 0)
        self.btn_connect = QPushButton(self.gridLayoutWidget)
        self.btn_connect.setObjectName(u"btn_connect")

        self.gridLayout.addWidget(self.btn_connect, 2, 1, 1, 1)

        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.label_5 = QLabel(self.gridLayoutWidget)
        self.label_5.setObjectName(u"label_5")

        self.verticalLayout_2.addWidget(self.label_5)

        self.label_6 = QLabel(self.gridLayoutWidget)
        self.label_6.setObjectName(u"label_6")

        self.verticalLayout_2.addWidget(self.label_6)


        self.gridLayout.addLayout(self.verticalLayout_2, 0, 2, 1, 1)

        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.status_led = QLabel(self.gridLayoutWidget)
        self.status_led.setObjectName(u"status_led")
        sizePolicy.setHeightForWidth(self.status_led.sizePolicy().hasHeightForWidth())
        self.status_led.setSizePolicy(sizePolicy)
        self.status_led.setMinimumSize(QSize(20, 20))
        self.status_led.setMaximumSize(QSize(20, 20))
        self.status_led.setStyleSheet(u"background-color: grey;\n"
"border-radius: 10px;")
        self.status_led.setFrameShape(QFrame.Shape.NoFrame)
        self.status_led.setScaledContents(False)
        self.status_led.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_led.setWordWrap(False)

        self.horizontalLayout_2.addWidget(self.status_led)


        self.gridLayout.addLayout(self.horizontalLayout_2, 0, 1, 1, 1)

        self.verticalLayoutWidget_2 = QWidget(self.centralwidget)
        self.verticalLayoutWidget_2.setObjectName(u"verticalLayoutWidget_2")
        self.verticalLayoutWidget_2.setGeometry(QRect(30, 130, 487, 89))
        self.verticalLayout_3 = QVBoxLayout(self.verticalLayoutWidget_2)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel(self.verticalLayoutWidget_2)
        self.label.setObjectName(u"label")

        self.verticalLayout_3.addWidget(self.label)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.line_browse = QLineEdit(self.verticalLayoutWidget_2)
        self.line_browse.setObjectName(u"line_browse")

        self.horizontalLayout.addWidget(self.line_browse)

        self.btn_browse = QPushButton(self.verticalLayoutWidget_2)
        self.btn_browse.setObjectName(u"btn_browse")

        self.horizontalLayout.addWidget(self.btn_browse)


        self.verticalLayout_3.addLayout(self.horizontalLayout)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 1015, 33))
        self.menuSetup = QMenu(self.menubar)
        self.menuSetup.setObjectName(u"menuSetup")
        self.menuTools = QMenu(self.menubar)
        self.menuTools.setObjectName(u"menuTools")
        self.menuAbout = QMenu(self.menubar)
        self.menuAbout.setObjectName(u"menuAbout")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.menubar.addAction(self.menuSetup.menuAction())
        self.menubar.addAction(self.menuTools.menuAction())
        self.menubar.addAction(self.menuAbout.menuAction())
        self.menuSetup.addAction(self.actionPort)
        self.menuTools.addAction(self.action_fw_generator)
        self.menuAbout.addAction(self.actionAbout)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"BootIt", None))
        self.actionPort.setText(QCoreApplication.translate("MainWindow", u"Port Settings", None))
        self.action_fw_generator.setText(QCoreApplication.translate("MainWindow", u"Bin2FW Converter", None))
        self.actionAbout.setText(QCoreApplication.translate("MainWindow", u"About", None))
        self.btn_erase.setText(QCoreApplication.translate("MainWindow", u"Erase", None))
        self.btn_flash.setText(QCoreApplication.translate("MainWindow", u"Flash", None))
        self.btn_launch.setText(QCoreApplication.translate("MainWindow", u"Launch APP", None))
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"Log", None))
        self.logText.setPlainText("")
        self.btn_clear.setText(QCoreApplication.translate("MainWindow", u"Clear", None))
        self.btn_connect.setText(QCoreApplication.translate("MainWindow", u"Connect", None))
        self.label_5.setText("")
        self.label_6.setText("")
        self.status_led.setText("")
        self.label.setText(QCoreApplication.translate("MainWindow", u"Select .bin to flash", None))
        self.btn_browse.setText(QCoreApplication.translate("MainWindow", u"Browse", None))
        self.menuSetup.setTitle(QCoreApplication.translate("MainWindow", u"Setup", None))
        self.menuTools.setTitle(QCoreApplication.translate("MainWindow", u"Tools", None))
        self.menuAbout.setTitle(QCoreApplication.translate("MainWindow", u"Help", None))
    # retranslateUi

