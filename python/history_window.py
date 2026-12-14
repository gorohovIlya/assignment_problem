# Form implementation generated from reading ui file 'history_window.ui'
#
# Created manually to match project style.

from PyQt6 import QtCore, QtGui, QtWidgets


class Ui_HistoryPage(object):
    def setupUi(self, HistoryPage):
        HistoryPage.setObjectName("HistoryPage")
        HistoryPage.resize(1200, 900)
        HistoryPage.setStyleSheet("background-color: rgb(255, 224, 193);")
        self.label_title = QtWidgets.QLabel(parent=HistoryPage)
        self.label_title.setGeometry(QtCore.QRect(100, 50, 1000, 60))
        font = QtGui.QFont()
        font.setPointSize(24)
        font.setBold(True)
        self.label_title.setFont(font)
        self.label_title.setStyleSheet("color: rgb(0, 0, 0);")
        self.label_title.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.label_title.setObjectName("label_title")
        self.label_hint = QtWidgets.QLabel(parent=HistoryPage)
        self.label_hint.setGeometry(QtCore.QRect(100, 120, 1000, 40))
        font = QtGui.QFont()
        font.setPointSize(14)
        self.label_hint.setFont(font)
        self.label_hint.setStyleSheet("color: rgb(0, 0, 0);")
        self.label_hint.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.label_hint.setObjectName("label_hint")
        self.table_history = QtWidgets.QTableWidget(parent=HistoryPage)
        self.table_history.setGeometry(QtCore.QRect(100, 180, 1000, 470))
        font = QtGui.QFont()
        font.setPointSize(12)
        self.table_history.setFont(font)
        self.table_history.setStyleSheet("QTableWidget {\n"
"    background-color: rgb(255, 224, 193);\n"
"    color: rgb(0, 0, 0);\n"
"    gridline-color: rgb(200, 160, 130);\n"
"    border: 1px solid rgb(200, 160, 130);\n"
"}\n"
"QTableWidget::item {\n"
"    background-color: rgb(255, 255, 255);\n"
"}\n"
"QTableWidget::item:selected {\n"
"    background-color: rgb(255, 200, 181);\n"
"    color: rgb(0, 0, 0);\n"
"}\n"
"QHeaderView::section {\n"
"    background-color: rgb(255, 200, 181);\n"
"    color: rgb(0, 0, 0);\n"
"    padding: 4px;\n"
"    border: 1px solid rgb(200, 160, 130);\n"
"}\n"
"QTableCornerButton::section {\n"
"    background-color: rgb(255, 200, 181);\n"
"}")
        self.table_history.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_history.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_history.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.SingleSelection)
        self.table_history.setColumnCount(3)
        self.table_history.setObjectName("table_history")
        self.table_history.setRowCount(0)
        item = QtWidgets.QTableWidgetItem()
        self.table_history.setHorizontalHeaderItem(0, item)
        item = QtWidgets.QTableWidgetItem()
        self.table_history.setHorizontalHeaderItem(1, item)
        item = QtWidgets.QTableWidgetItem()
        self.table_history.setHorizontalHeaderItem(2, item)
        self.table_history.horizontalHeader().setDefaultSectionSize(200)
        self.table_history.horizontalHeader().setStretchLastSection(True)
        self.table_history.verticalHeader().setDefaultSectionSize(40)
        self.btn_back = QtWidgets.QPushButton(parent=HistoryPage)
        self.btn_back.setGeometry(QtCore.QRect(100, 700, 260, 90))
        font = QtGui.QFont()
        font.setPointSize(18)
        self.btn_back.setFont(font)
        self.btn_back.setStyleSheet("background-color: rgb(255, 200, 181);\n"
"color: rgb(0, 0, 0);")
        self.btn_back.setObjectName("btn_back")
        self.btn_open = QtWidgets.QPushButton(parent=HistoryPage)
        self.btn_open.setGeometry(QtCore.QRect(840, 700, 260, 90))
        font = QtGui.QFont()
        font.setPointSize(18)
        self.btn_open.setFont(font)
        self.btn_open.setStyleSheet("background-color: rgb(255, 200, 181);\n"
"color: rgb(0, 0, 0);")
        self.btn_open.setObjectName("btn_open")

        self.retranslateUi(HistoryPage)
        QtCore.QMetaObject.connectSlotsByName(HistoryPage)

    def retranslateUi(self, HistoryPage):
        _translate = QtCore.QCoreApplication.translate
        HistoryPage.setWindowTitle(_translate("HistoryPage", "История решений"))
        self.label_title.setText(_translate("HistoryPage", "История решений"))
        self.label_hint.setText(_translate("HistoryPage", "Выберите запись и нажмите «Открыть»"))
        item = self.table_history.horizontalHeaderItem(0)
        item.setText(_translate("HistoryPage", "ID"))
        item = self.table_history.horizontalHeaderItem(1)
        item.setText(_translate("HistoryPage", "Дата"))
        item = self.table_history.horizontalHeaderItem(2)
        item.setText(_translate("HistoryPage", "Файл решения (JSON)"))
        self.btn_back.setText(_translate("HistoryPage", "На главную"))
        self.btn_open.setText(_translate("HistoryPage", "Открыть"))
