from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QLineEdit, QComboBox,
    QPushButton, QLabel, QFrame, QMessageBox, QTableWidget,
    QTableWidgetItem
)


class PaymentsWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db

        layout = QVBoxLayout(self)

        # ===== Верхняя часть: Расчёт провозной платы по накладной =====
        top_frame = QFrame()
        top_frame.setFrameShape(QFrame.Box)
        top_frame.setLineWidth(2)
        top_layout = QVBoxLayout(top_frame)

        lbl1 = QLabel("Расчёт провозной платы по накладной")
        lbl1.setAlignment(Qt.AlignCenter)
        lbl1.setStyleSheet("font-weight: bold;")
        top_layout.addWidget(lbl1)

        form = QFormLayout()
        self.waybill_combo = QComboBox()
        self.distance_edit = QLineEdit()
        self.distance_edit.setPlaceholderText("Расстояние, км")
        self.tariff_combo = QComboBox()
        self.calc_btn = QPushButton("Рассчитать")
        self.calc_btn.clicked.connect(self.calculate)

        form.addRow("Накладная:", self.waybill_combo)
        form.addRow("Расстояние:", self.distance_edit)
        form.addRow("Тарифная схема:", self.tariff_combo)
        form.addRow("", self.calc_btn)
        top_layout.addLayout(form)

        self.result_label = QLabel("Провозная плата: —")
        top_layout.addWidget(self.result_label)

        layout.addWidget(top_frame)

        # ===== Нижняя часть: Статус взаиморасчетов =====
        bottom_frame = QFrame()
        bottom_frame.setFrameShape(QFrame.Box)
        bottom_frame.setLineWidth(2)
        bottom_layout = QVBoxLayout(bottom_frame)

        lbl2 = QLabel("Статус взаиморасчетов:")
        lbl2.setStyleSheet("font-weight: bold;")
        bottom_layout.addWidget(lbl2)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(
            ["Накладная", "Сумма", "Дата", "Статус"]
        )
        bottom_layout.addWidget(self.table)

        layout.addWidget(bottom_frame)

        self.load_combos()
        self.load_payments()

    def load_combos(self):
        self.waybill_combo.clear()
        for r in self.db.query(
            "SELECT waybill_id, waybill_number FROM waybill ORDER BY waybill_id"
        ):
            self.waybill_combo.addItem(r["waybill_number"], r["waybill_id"])

        self.tariff_combo.clear()
        for r in self.db.query(
            "SELECT tariff_id, tariff_id::text AS name FROM tariff ORDER BY tariff_id"
        ):
            self.tariff_combo.addItem(f"Схема {r['name']}", r["tariff_id"])

    def load_payments(self):
        rows = self.db.query(
            """SELECT w.waybill_number, p.amount, p.payment_date, p.status
               FROM payment p
               JOIN waybill w ON w.waybill_id = p.waybill_id
               ORDER BY p.payment_id DESC"""
        )
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(r["waybill_number"])))
            self.table.setItem(i, 1, QTableWidgetItem(str(r["amount"])))
            self.table.setItem(i, 2, QTableWidgetItem(str(r["payment_date"])))
            self.table.setItem(i, 3, QTableWidgetItem(str(r["status"])))

    def calculate(self):
        try:
            distance = int(self.distance_edit.text() or 0)
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Введите расстояние числом")
            return

        try:
            rows = self.db.query(
                "SELECT rate FROM tariff WHERE distance <= %s "
                "ORDER BY distance DESC LIMIT 1",
                (distance or 500,),
            )
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", str(e))
            return

        if not rows:
            self.result_label.setText("Провозная плата: тариф не найден")
            return

        try:
            rate = float(rows[0]["rate"])
        except (KeyError, TypeError, ValueError):
            self.result_label.setText("Провозная плата: некорректный тариф")
            return

        amount = rate * (distance or 500) / 100.0
        self.result_label.setText(f"Провозная плата: {amount:.2f} руб.")