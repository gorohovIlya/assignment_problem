import sys

from PyQt6 import QtCore, QtGui, QtWidgets
from PyQt6.QtWidgets import QMessageBox

from file_loader import load_efficiency_table
from main import Ui_MainWindow
from about_project_window import Ui_widget
from first_step_window import Ui_FirstStepPage
from step2_window import Ui_Step2Page
from step3_window import Ui_Step3Page
from result_window import Ui_ResultPage
from help_window import Ui_HelpPage
from add_worker_dialog import Ui_AddWorkerDialog


class AddWorkerDialog(QtWidgets.QDialog):
    """Диалог ввода эффективности нового работника по каждой работе."""

    def __init__(self, works_count, parent=None):
        super().__init__(parent)
        self.ui = Ui_AddWorkerDialog()
        self.ui.setupUi(self)

        self._spins = []
        for i in range(works_count):
            spin = QtWidgets.QDoubleSpinBox()
            spin.setRange(0, 1_000_000_000)
            spin.setDecimals(2)
            spin.setValue(0)
            spin.setMinimumWidth(120)
            self.ui.form_layout.addRow(f"Работа {i + 1}", spin)
            self._spins.append(spin)

        self.ui.btn_ok.clicked.connect(self.accept)
        self.ui.btn_cancel.clicked.connect(self.reject)

    def values(self):
        return [spin.value() for spin in self._spins]


class App(QtWidgets.QMainWindow):
    """Главное окно приложения со страницами в QStackedWidget."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Главная страница")

        # главная страница из main_window.ui
        self.home_ui = Ui_MainWindow()
        self.home_ui.setupUi(self)

        # страница «О проекте» из about_project_window.ui
        self.about_page = QtWidgets.QWidget()
        self.about_ui = Ui_widget()
        self.about_ui.setupUi(self.about_page)

        # первый шаг из first_step_window.ui
        self.step1_page = QtWidgets.QWidget()
        self.step1_ui = Ui_FirstStepPage()
        self.step1_ui.setupUi(self.step1_page)

        # второй шаг из step2_window.ui
        self.step2_page = QtWidgets.QWidget()
        self.step2_ui = Ui_Step2Page()
        self.step2_ui.setupUi(self.step2_page)

        # третий шаг из step3_window.ui
        self.step3_page = QtWidgets.QWidget()
        self.step3_ui = Ui_Step3Page()
        self.step3_ui.setupUi(self.step3_page)

        # страница результата из result_window.ui
        self.result_page = QtWidgets.QWidget()
        self.result_ui = Ui_ResultPage()
        self.result_ui.setupUi(self.result_page)

        # страница помощи из help.ui
        self.help_page = QtWidgets.QWidget()
        self.help_ui = Ui_HelpPage()
        self.help_ui.setupUi(self.help_page)

        # контейнер страниц
        self.stack = QtWidgets.QStackedWidget()
        self.stack.addWidget(self.home_ui.centralwidget)  # индекс 0 — главная
        self.stack.addWidget(self.about_page)             # индекс 1 — о проекте
        self.stack.addWidget(self.step1_page)             # индекс 2 — первый шаг
        self.stack.addWidget(self.step2_page)             # индекс 3 — второй шаг
        self.stack.addWidget(self.step3_page)             # индекс 4 — третий шаг
        self.stack.addWidget(self.result_page)            # индекс 5 — решение
        self.stack.addWidget(self.help_page)              # индекс 6 — помощь
        self.setCentralWidget(self.stack)

        # навигация между страницами
        self.home_ui.btn_about.clicked.connect(self.show_about)
        self.home_ui.btn_help.clicked.connect(self.show_help)
        self.home_ui.btn_solve.clicked.connect(self.show_step1)
        self.about_ui.btn_home.clicked.connect(self.show_home)
        self.help_ui.btn_home.clicked.connect(self.show_home)
        self.step1_ui.btn_back.clicked.connect(self.show_home)
        self.step1_ui.btn_next.clicked.connect(self.go_step2)
        self.step2_ui.btn_back.clicked.connect(self.show_step1)
        self.step2_ui.btn_add_worker.clicked.connect(self.add_worker)
        self.step2_ui.btn_import.clicked.connect(self.load_from_file)
        self.step2_ui.btn_next.clicked.connect(self.show_step3)
        self.step3_ui.btn_back.clicked.connect(self.show_step2)
        self.step3_ui.btn_solve.clicked.connect(self.show_result)
        self.result_ui.btn_home.clicked.connect(self.show_home)

        # лимиты, заданные на первом шаге
        self.works_limit = 0
        self.workers_limit = 0

    def go_step2(self):
        works = self._read_count(self.step1_ui.edit_works, "работ")
        workers = self._read_count(self.step1_ui.edit_workers, "работников")
        if works is None or workers is None:
            return
        self.prepare_step2(works, workers)
        self.show_step2()

    def _read_count(self, edit, what):
        text = edit.toPlainText().strip()
        try:
            value = int(text)
        except ValueError:
            QMessageBox.critical(self, "Ошибка", f"Число {what} должно быть целым!")
            return None
        if value < 1:
            QMessageBox.critical(self, "Ошибка", f"Число {what} должно быть больше нуля!")
            return None
        return value

    def prepare_step2(self, works, workers):
        table = self.step2_ui.table_workers
        if works != self.works_limit or workers != self.workers_limit:
            table.clearContents()
            table.setRowCount(0)
        self.works_limit = works
        self.workers_limit = workers
        if table.columnCount() != works:
            table.setColumnCount(works)
            table.setHorizontalHeaderLabels([str(i + 1) for i in range(works)])

    def add_worker(self):
        table = self.step2_ui.table_workers
        if table.rowCount() >= self.workers_limit:
            QMessageBox.warning(
                self,
                "Предупреждение",
                f"Вы уже добавили всех работников ({self.workers_limit}).",
            )
            return

        dialog = AddWorkerDialog(table.columnCount(), self)
        if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
            return

        row = table.rowCount()
        table.insertRow(row)
        table.setVerticalHeaderItem(row, QtWidgets.QTableWidgetItem(f"Работник {row + 1}"))
        for col, value in enumerate(dialog.values()):
            item = QtWidgets.QTableWidgetItem(f"{value:g}")
            item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            item.setBackground(QtGui.QBrush(QtGui.QColor(255, 255, 255)))
            table.setItem(row, col, item)

    def load_from_file(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Загрузить данные", "", "Текстовые и CSV (*.txt *.csv);;Все файлы (*)"
        )
        if not path:
            return
        try:
            works, workers, values = load_efficiency_table(
                path, self.works_limit, self.workers_limit
            )
        except (OSError, UnicodeDecodeError, ValueError) as error:
            QMessageBox.critical(self, "Ошибка загрузки", str(error))
            return

        table = self.step2_ui.table_workers
        table.clearContents()
        table.setRowCount(0)
        table.setColumnCount(self.works_limit)
        table.setHorizontalHeaderLabels(works)
        for row, (worker, efficiencies) in enumerate(zip(workers, values)):
            table.insertRow(row)
            table.setVerticalHeaderItem(row, QtWidgets.QTableWidgetItem(worker))
            for col, value in enumerate(efficiencies):
                item = QtWidgets.QTableWidgetItem(f"{value:g}")
                item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                item.setBackground(QtGui.QBrush(QtGui.QColor(255, 255, 255)))
                table.setItem(row, col, item)

    def show_about(self):
        self.setWindowTitle("О проекте")
        self.stack.setCurrentWidget(self.about_page)

    def show_help(self):
        self.setWindowTitle("Помощь")
        self.stack.setCurrentWidget(self.help_page)

    def show_step1(self):
        self.setWindowTitle("Первый шаг")
        self.stack.setCurrentWidget(self.step1_page)

    def show_step2(self):
        self.setWindowTitle("Второй шаг")
        self.stack.setCurrentWidget(self.step2_page)

    def show_step3(self):
        self.setWindowTitle("Третий шаг")
        self.stack.setCurrentWidget(self.step3_page)

    def show_result(self):
        self._fill_result_table()
        self.setWindowTitle("Решение")
        self.stack.setCurrentWidget(self.result_page)

    def _fill_result_table(self):
        source = self.step2_ui.table_workers
        target = self.result_ui.table_data
        columns = source.columnCount()
        target.clearContents()
        target.setRowCount(0)
        target.setColumnCount(columns)
        target.setHorizontalHeaderLabels(
            [
                source.horizontalHeaderItem(col).text()
                if source.horizontalHeaderItem(col)
                else str(col + 1)
                for col in range(columns)
            ]
        )
        for row in range(source.rowCount()):
            target.insertRow(row)
            header = source.verticalHeaderItem(row)
            target.setVerticalHeaderItem(
                row,
                QtWidgets.QTableWidgetItem(
                    header.text() if header else f"Работник {row + 1}"
                ),
            )
            for col in range(columns):
                cell = source.item(row, col)
                item = QtWidgets.QTableWidgetItem(cell.text() if cell else "")
                item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                item.setBackground(QtGui.QBrush(QtGui.QColor(255, 255, 255)))
                target.setItem(row, col, item)

    def show_home(self):
        self.setWindowTitle("Главная страница")
        self.stack.setCurrentWidget(self.home_ui.centralwidget)


def main():
    app = QtWidgets.QApplication(sys.argv)
    window = App()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
