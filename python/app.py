import sys
from datetime import datetime
from pathlib import Path

from PyQt6 import QtCore, QtGui, QtWidgets
from PyQt6.QtWidgets import QMessageBox

try:
    import assignment_problem as ap
except ImportError:
    ap = None

from file_loader import load_efficiency_table
import history_store
from main import Ui_MainWindow
from about_project_window import Ui_widget
from first_step_window import Ui_FirstStepPage
from step2_window import Ui_Step2Page
from step3_window import Ui_Step3Page
from result_window import Ui_ResultPage
from help_window import Ui_HelpPage
from history_window import Ui_HistoryPage
from add_worker_dialog import Ui_AddWorkerDialog


MAX_DISPLAY_ASSIGNMENTS = 20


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

        # страница истории из history_window.ui
        self.history_page = QtWidgets.QWidget()
        self.history_ui = Ui_HistoryPage()
        self.history_ui.setupUi(self.history_page)

        # контейнер страниц
        self.stack = QtWidgets.QStackedWidget()
        self.stack.addWidget(self.home_ui.centralwidget)  # индекс 0 — главная
        self.stack.addWidget(self.about_page)             # индекс 1 — о проекте
        self.stack.addWidget(self.step1_page)             # индекс 2 — первый шаг
        self.stack.addWidget(self.step2_page)             # индекс 3 — второй шаг
        self.stack.addWidget(self.step3_page)             # индекс 4 — третий шаг
        self.stack.addWidget(self.result_page)            # индекс 5 — решение
        self.stack.addWidget(self.help_page)              # индекс 6 — помощь
        self.stack.addWidget(self.history_page)           # индекс 7 — история
        self.setCentralWidget(self.stack)

        # навигация между страницами
        self.home_ui.btn_about.clicked.connect(self.show_about)
        self.home_ui.btn_help.clicked.connect(self.show_help)
        self.home_ui.btn_solve.clicked.connect(self.show_step1)
        self.home_ui.btn_history.clicked.connect(self.show_history)
        self.about_ui.btn_home.clicked.connect(self.show_home)
        self.help_ui.btn_home.clicked.connect(self.show_home)
        self.step1_ui.btn_back.clicked.connect(self.show_home)
        self.step1_ui.btn_next.clicked.connect(self.go_step2)
        self.step2_ui.btn_back.clicked.connect(self.show_step1)
        self.step2_ui.btn_add_worker.clicked.connect(self.add_worker)
        self.step2_ui.btn_import.clicked.connect(self.load_from_file)
        self.step2_ui.btn_next.clicked.connect(self.show_step3)
        self.step3_ui.btn_back.clicked.connect(self.show_step2)
        self.step3_ui.btn_solve.clicked.connect(self.solve_and_show_result)
        self.result_ui.btn_home.clicked.connect(self.show_home)
        self.result_ui.btn_save.clicked.connect(self.save_result_to_file)
        self.history_ui.btn_back.clicked.connect(self.show_home)
        self.history_ui.btn_open.clicked.connect(self.open_selected_history_solution)
        self.history_ui.table_history.cellDoubleClicked.connect(self.open_selected_history_solution)

        # лимиты, заданные на первом шаге
        self.works_limit = 0
        self.workers_limit = 0
        self.assignment_result = None
        self.current_payload = None
        history_store.init_db()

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

    def show_history(self):
        try:
            rows = history_store.list_solutions()
        except Exception as error:
            QMessageBox.critical(self, "Ошибка истории", f"Не удалось загрузить историю: {error}")
            return

        table = self.history_ui.table_history
        table.setRowCount(0)
        for row_data in rows:
            row = table.rowCount()
            table.insertRow(row)
            id_item = QtWidgets.QTableWidgetItem(str(row_data.get("id", "")))
            id_item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            id_item.setData(QtCore.Qt.ItemDataRole.UserRole, row_data.get("json_path", ""))
            date_item = QtWidgets.QTableWidgetItem(str(row_data.get("created_at", "")))
            date_item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            path_item = QtWidgets.QTableWidgetItem(str(row_data.get("json_path", "")))
            table.setItem(row, 0, id_item)
            table.setItem(row, 1, date_item)
            table.setItem(row, 2, path_item)

        self.setWindowTitle("История решений")
        self.stack.setCurrentWidget(self.history_page)

    def open_selected_history_solution(self, *_args):
        table = self.history_ui.table_history
        row = table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "История", "Выберите запись из списка.")
            return

        item = table.item(row, 0)
        json_path = item.data(QtCore.Qt.ItemDataRole.UserRole) if item else None
        if not json_path:
            json_path = table.item(row, 2).text() if table.item(row, 2) else ""

        try:
            payload = history_store.load_solution(json_path)
        except Exception as error:
            QMessageBox.critical(self, "Ошибка истории", f"Не удалось открыть решение: {error}")
            return

        # normalize types
        payload["assignments"] = [tuple(pair) for pair in payload.get("assignments", [])]
        self.current_payload = payload
        self.assignment_result = None
        self._show_result_payload(payload)
        self.setWindowTitle("Решение")
        self.stack.setCurrentWidget(self.result_page)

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

    def _read_matrix_from_table(self):
        table = self.step2_ui.table_workers
        rows = table.rowCount()
        cols = table.columnCount()
        if rows == 0 or cols == 0:
            QMessageBox.critical(self, "Ошибка", "Таблица пуста. Добавьте данные на втором шаге.")
            return None
        if rows != self.workers_limit:
            QMessageBox.critical(
                self,
                "Ошибка",
                f"Заполнено работников: {rows}, ожидалось: {self.workers_limit}.",
            )
            return None

        matrix = []
        for row in range(rows):
            row_values = []
            for col in range(cols):
                item = table.item(row, col)
                text = item.text().strip() if item else ""
                if not text:
                    QMessageBox.critical(
                        self,
                        "Ошибка",
                        f"Пустая ячейка: работник {row + 1}, работа {col + 1}.",
                    )
                    return None
                try:
                    value = float(text.replace(",", "."))
                except ValueError:
                    QMessageBox.critical(
                        self,
                        "Ошибка",
                        f"Некорректное число в ячейке: работник {row + 1}, работа {col + 1}.",
                    )
                    return None
                row_values.append(value)
            matrix.append(row_values)
        return matrix

    def _format_assignment_result(self, payload):
        assignments = sorted(payload.get("assignments", []))
        mode_line = "Режим: максимум" if payload.get("maximize") else "Режим: минимум"
        total_line = f"Итоговая стоимость: {payload.get('total_cost', 0):g}"

        if len(assignments) > MAX_DISPLAY_ASSIGNMENTS:
            return "Сильно большой объем данных, невозможно включить просмотр.\n" + mode_line + "\n" + total_line

        row_names = payload.get("workers", [])
        col_names = payload.get("works", [])
        lines = []
        for row, col in assignments:
            worker_name = row_names[row] if row < len(row_names) else f"Работник {row + 1}"
            job_name = col_names[col] if col < len(col_names) else str(col + 1)
            lines.append(f"({worker_name} на работу {job_name})")

        lines.append(mode_line)
        lines.append(total_line)
        return "\n".join(lines)

    def solve_and_show_result(self):
        if ap is None:
            QMessageBox.critical(
                self,
                "Ошибка",
                "Модуль assignment_problem не установлен. Соберите его командой: maturin develop",
            )
            return

        matrix = self._read_matrix_from_table()
        if matrix is None:
            return

        maximize = self.step2_ui.combo_optimize.currentIndex() == 1
        try:
            result = ap.solve_with_steps(matrix, maximize=maximize)
        except ValueError as error:
            QMessageBox.critical(self, "Ошибка решения", str(error))
            return
        except Exception as error:
            QMessageBox.critical(self, "Ошибка решения", f"Не удалось выполнить решение: {error}")
            return

        row_names, col_names = self._table_headers()
        payload = {
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "workers": row_names,
            "works": col_names,
            "matrix": matrix,
            "assignments": [list(pair) for pair in result.assignments],
            "total_cost": result.total_cost,
            "maximize": maximize,
        }

        try:
            solution_id, json_path = history_store.save_solution(payload)
            payload["id"] = solution_id
            payload["json_path"] = json_path
        except Exception as error:
            QMessageBox.warning(self, "История", f"Решение выполнено, но не удалось сохранить историю: {error}")

        self.assignment_result = result
        self.current_payload = payload
        self._show_result_payload(payload)
        self.setWindowTitle("Решение")
        self.stack.setCurrentWidget(self.result_page)

    def _table_headers(self):
        if self.current_payload:
            return list(self.current_payload.get("workers", [])), list(self.current_payload.get("works", []))
        table = self.step2_ui.table_workers
        columns = [
            table.horizontalHeaderItem(col).text() if table.horizontalHeaderItem(col) else str(col + 1)
            for col in range(table.columnCount())
        ]
        rows = []
        for row in range(table.rowCount()):
            header = table.verticalHeaderItem(row)
            rows.append(header.text() if header else f"Работник {row + 1}")
        return rows, columns

    def _matrix_from_payload_or_table(self):
        if self.current_payload and "matrix" in self.current_payload:
            return self.current_payload["matrix"]
        table = self.step2_ui.table_workers
        matrix = []
        for row in range(table.rowCount()):
            row_values = []
            for col in range(table.columnCount()):
                item = table.item(row, col)
                text = item.text().strip() if item and item.text() else ""
                try:
                    row_values.append(float(text.replace(",", ".")))
                except ValueError:
                    row_values.append(text)
            matrix.append(row_values)
        return matrix

    def _assignment_lines(self, payload=None):
        payload = payload or self.current_payload or {}
        row_names = payload.get("workers", [])
        col_names = payload.get("works", [])
        lines = []
        for row, col in sorted(payload.get("assignments", [])):
            worker_name = row_names[row] if row < len(row_names) else f"Работник {row + 1}"
            job_name = col_names[col] if col < len(col_names) else str(col + 1)
            lines.append(f"({worker_name} на работу {job_name})")
        return lines

    def _build_result_markdown(self):
        payload = self.current_payload or {}
        row_names, col_names = self._table_headers()
        matrix = self._matrix_from_payload_or_table()

        lines = [
            "# Результат решения задачи о назначениях",
            "",
            "## Исходные данные",
            "",
        ]

        header = "| Работник | " + " | ".join(col_names) + " |"
        separator = "|---|" + "|".join(["---:" for _ in col_names]) + "|"
        lines.extend([header, separator])
        for row, worker_name in enumerate(row_names):
            values = []
            for col in range(len(col_names)):
                value = matrix[row][col] if row < len(matrix) and col < len(matrix[row]) else ""
                values.append(f"{value:g}" if isinstance(value, (int, float)) else str(value))
            lines.append("| " + worker_name + " | " + " | ".join(values) + " |")

        lines.extend(["", "## Назначения", ""])
        for line in self._assignment_lines(payload):
            lines.append(f"- {line}")

        mode = "Максимум" if payload.get("maximize") else "Минимум"
        lines.extend(
            [
                "",
                f"**Режим:** {mode}",
                f"**Итоговая стоимость:** {payload.get('total_cost', 0):g}",
                "",
            ]
        )
        return "\n".join(lines)

    def _build_result_html(self):
        payload = self.current_payload or {}
        row_names, col_names = self._table_headers()
        matrix = self._matrix_from_payload_or_table()

        def esc(value):
            return (
                str(value)
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
            )

        html = [
            "<html><head><meta charset='utf-8'>",
            "<style>",
            "body { font-family: sans-serif; color: #000000; }",
            "table { border-collapse: collapse; margin: 12px 0; width: 100%; }",
            "th, td { border: 1px solid #999; padding: 6px 8px; text-align: center; color: #000000; }",
            "th { background: #f2d7c4; }",
            "h1 { font-size: 22px; }",
            "h2 { font-size: 16px; margin-top: 18px; }",
            "</style></head><body>",
            "<h1>Результат решения задачи о назначениях</h1>",
            "<h2>Исходные данные</h2>",
            "<table><tr><th>Работник</th>",
        ]
        for col_name in col_names:
            html.append(f"<th>{esc(col_name)}</th>")
        html.append("</tr>")
        for row, worker_name in enumerate(row_names):
            html.append(f"<tr><td>{esc(worker_name)}</td>")
            for col in range(len(col_names)):
                value = matrix[row][col] if row < len(matrix) and col < len(matrix[row]) else ""
                text = f"{value:g}" if isinstance(value, (int, float)) else str(value)
                html.append(f"<td>{esc(text)}</td>")
            html.append("</tr>")
        html.append("</table>")

        html.append("<h2>Назначения</h2><ul>")
        for line in self._assignment_lines(payload):
            html.append(f"<li>{esc(line)}</li>")
        html.append("</ul>")
        mode = "Максимум" if payload.get("maximize") else "Минимум"
        html.append(f"<p><strong>Режим:</strong> {esc(mode)}</p>")
        html.append(f"<p><strong>Итоговая стоимость:</strong> {esc(f'{payload.get('total_cost', 0):g}')}</p>")
        html.append("</body></html>")
        return "".join(html)

    def save_result_to_file(self):
        if self.current_payload is None:
            QMessageBox.warning(self, "Нет результата", "Сначала выполните решение на третьем шаге.")
            return

        path, selected_filter = QtWidgets.QFileDialog.getSaveFileName(
            self,
            "Сохранить результат",
            "result.md",
            "Markdown (*.md);;PDF (*.pdf);;Все файлы (*)",
        )
        if not path:
            return

        file_path = Path(path)
        suffix = file_path.suffix.lower()
        if "PDF" in selected_filter or suffix == ".pdf":
            if suffix != ".pdf":
                file_path = file_path.with_suffix(".pdf")
            try:
                from PyQt6.QtPrintSupport import QPrinter

                printer = QPrinter(QPrinter.PrinterMode.HighResolution)
                printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
                printer.setOutputFileName(str(file_path))
                doc = QtGui.QTextDocument()
                doc.setHtml(self._build_result_html())
                doc.print(printer)
            except Exception as error:
                QMessageBox.critical(self, "Ошибка сохранения", f"Не удалось сохранить PDF: {error}")
                return
        else:
            if suffix != ".md":
                file_path = file_path.with_suffix(".md")
            try:
                file_path.write_text(self._build_result_markdown(), encoding="utf-8")
            except OSError as error:
                QMessageBox.critical(self, "Ошибка сохранения", f"Не удалось сохранить файл: {error}")
                return

        QMessageBox.information(self, "Сохранено", f"Результат сохранён в файл:\n{file_path}")

    def _fill_result_table(self, payload=None):
        payload = payload or self.current_payload
        target = self.result_ui.table_data
        if not payload:
            source = self.step2_ui.table_workers
            columns = source.columnCount()
            target.clearContents()
            target.setRowCount(0)
            target.setColumnCount(columns)
            target.setHorizontalHeaderLabels(
                [
                    source.horizontalHeaderItem(col).text() if source.horizontalHeaderItem(col) else str(col + 1)
                    for col in range(columns)
                ]
            )
            for row in range(source.rowCount()):
                target.insertRow(row)
                header = source.verticalHeaderItem(row)
                target.setVerticalHeaderItem(
                    row,
                    QtWidgets.QTableWidgetItem(header.text() if header else f"Работник {row + 1}"),
                )
                for col in range(columns):
                    cell = source.item(row, col)
                    item = QtWidgets.QTableWidgetItem(cell.text() if cell else "")
                    item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                    item.setBackground(QtGui.QBrush(QtGui.QColor(255, 255, 255)))
                    target.setItem(row, col, item)
            return

        workers = payload.get("workers", [])
        works = payload.get("works", [])
        matrix = payload.get("matrix", [])
        target.clearContents()
        target.setRowCount(0)
        target.setColumnCount(len(works))
        target.setHorizontalHeaderLabels([str(name) for name in works])
        for row, worker_name in enumerate(workers):
            target.insertRow(row)
            target.setVerticalHeaderItem(row, QtWidgets.QTableWidgetItem(str(worker_name)))
            for col in range(len(works)):
                value = matrix[row][col] if row < len(matrix) and col < len(matrix[row]) else ""
                text = f"{value:g}" if isinstance(value, (int, float)) else str(value)
                item = QtWidgets.QTableWidgetItem(text)
                item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                item.setBackground(QtGui.QBrush(QtGui.QColor(255, 255, 255)))
                target.setItem(row, col, item)

    def _show_result_payload(self, payload):
        self._fill_result_table(payload)
        self.result_ui.text_result.setPlainText(self._format_assignment_result(payload))

    def show_home(self):
        self.setWindowTitle("Главная страница")
        self.stack.setCurrentWidget(self.home_ui.centralwidget)


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet("QWidget { color: #000000; }")
    window = App()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
