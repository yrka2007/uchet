from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QLineEdit,
    QComboBox, QPushButton, QMessageBox, QHBoxLayout, QLabel
)
from reports import export_orders_pdf


class OrdersWidget(QWidget):
    def __init__(self, db, user):
        super().__init__()
        self.db = db
        self.user = user

        layout = QVBoxLayout(self)

        form = QFormLayout()

        self.sender_edit = QLineEdit()
        self.sender_edit.setPlaceholderText("Наименование грузоотправителя, ИНН")

        self.station_from = QComboBox()
        self.station_to = QComboBox()
        self.cargo_combo = QComboBox()
        self.wagon_combo = QComboBox()
        self.weight_edit = QLineEdit()
        self.weight_edit.setPlaceholderText("Масса груза, т")

        form.addRow("Грузоотправитель:", self.sender_edit)
        form.addRow("Станция отправления:", self.station_from)
        form.addRow("Станция назначения:", self.station_to)
        form.addRow("Груз (ЕТСНГ):", self.cargo_combo)
        form.addRow("Тип вагона:", self.wagon_combo)
        form.addRow("Масса груза:", self.weight_edit)

        layout.addLayout(form)

        btn_row = QHBoxLayout()
        btn_calc = QPushButton("Рассчитать стоимость")
        btn_create = QPushButton("Сформировать накладную")
        btn_print = QPushButton("Печать")

        btn_calc.clicked.connect(self.calculate)
        btn_create.clicked.connect(self.create_waybill)
        btn_print.clicked.connect(self.export_pdf)

        btn_row.addWidget(btn_calc)
        btn_row.addWidget(btn_create)
        btn_row.addWidget(btn_print)
        layout.addLayout(btn_row)

        self.result_label = QLabel("")
        layout.addWidget(self.result_label)
        layout.addStretch()

        self.load_combos()

    def load_combos(self):
        self.station_from.clear()
        self.station_to.clear()
        for r in self.db.query("SELECT station_id, station_name FROM station ORDER BY station_id"):
            self.station_from.addItem(r["station_name"], r["station_id"])
            self.station_to.addItem(r["station_name"], r["station_id"])

        self.cargo_combo.clear()
        for r in self.db.query("SELECT cargo_id, cargo_name FROM cargo ORDER BY cargo_id"):
            self.cargo_combo.addItem(r["cargo_name"], r["cargo_id"])

        self.wagon_combo.clear()
        for r in self.db.query("SELECT wagon_type_id, type_name FROM wagon_type ORDER BY wagon_type_id"):
            self.wagon_combo.addItem(r["type_name"], r["wagon_type_id"])

    def calculate(self):
        try:
            distance = int(self.weight_edit.text() or 0)
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Введите массу числом")
            return
        amount = self.db.calculate_tariff(
            self.cargo_combo.currentData(),
            self.wagon_combo.currentData(),
            distance or 500,
        )
        if amount is None:
            self.result_label.setText("Тариф не найден")
        else:
            self.result_label.setText(f"Провозная плата: {amount:.2f} руб.")

    def create_waybill(self):
        try:
            self.db.execute(
                """INSERT INTO transport_order
                   (station_from, station_to, cargo_id, status)
                   VALUES (%s, %s, %s, 'создана')""",
                (
                    self.station_from.currentData(),
                    self.station_to.currentData(),
                    self.cargo_combo.currentData(),
                ),
            )
            QMessageBox.information(self, "Готово", "Заявка создана")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def export_pdf(self):
        rows = self.db.query(
            """SELECT o.order_id, s1.station_name AS station_from,
                      s2.station_name AS station_to, c.cargo_name, o.status
               FROM transport_order o
               JOIN station s1 ON s1.station_id = o.station_from
               JOIN station s2 ON s2.station_id = o.station_to
               JOIN cargo c ON c.cargo_id = o.cargo_id"""
        )
        path = export_orders_pdf(rows)
        QMessageBox.information(self, "Готово", f"Отчёт сохранён: {path}")