from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QLabel
)


class WagonsWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)

        lbl = QLabel("Доступные вагоны на станции:")
        lbl.setStyleSheet("font-weight: bold;")
        layout.addWidget(lbl)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Номер вагона", "Тип", "Вес", "Статус", "Назначение"]
        )
        layout.addWidget(self.table)

        btn_row = QHBoxLayout()
        btn_send = QPushButton("Отправить поезд")
        btn_track = QPushButton("Отслеживание на карте участков")
        btn_refresh = QPushButton("Обновить")

        btn_send.clicked.connect(self.send_train)
        btn_track.clicked.connect(self.track)
        btn_refresh.clicked.connect(self.load)

        btn_row.addWidget(btn_send)
        btn_row.addWidget(btn_track)
        btn_row.addWidget(btn_refresh)
        layout.addLayout(btn_row)

        self.load()

    def load(self):
        rows = self.db.query(
            """SELECT w.wagon_id, w.inventory_num, m.model_name,
                      w.capacity, w.status
               FROM wagon w
               JOIN wagon_model m ON m.model_id = w.model_id
               ORDER BY w.wagon_id"""
        )
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(r["inventory_num"]))
            self.table.setItem(i, 1, QTableWidgetItem(r["model_name"]))
            self.table.setItem(i, 2, QTableWidgetItem(r["capacity"] or ""))
            self.table.setItem(i, 3, QTableWidgetItem(r["status"]))
            self.table.setItem(i, 4, QTableWidgetItem("—"))

    def send_train(self):
        # MVP: меняем статус выбранного вагона
        row = self.table.currentRow()
        if row < 0:
            return
        try:
            inv = self.table.item(row, 0).text()
            self.db.execute(
                "UPDATE wagon SET status='в рейсе' WHERE inventory_num=%s",
                (inv,),
            )
            self.load()
        except Exception as e:
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Ошибка", str(e))

    def track(self):
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.information(self, "Карта", "Раздел в разработке")