from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QTabWidget
)


class ReferencesWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # --- Станции ---
        self.stations_table = QTableWidget()
        self.stations_table.setColumnCount(3)
        self.stations_table.setHorizontalHeaderLabels(
            ["ID", "Код ЕСР", "Наименование станции"]
        )
        self.tabs.addTab(self.stations_table, "Станции")

        # --- Грузы ---
        self.cargo_table = QTableWidget()
        self.cargo_table.setColumnCount(3)
        self.cargo_table.setHorizontalHeaderLabels(
            ["ID", "Код ЕТСНГ", "Наименование груза"]
        )
        self.tabs.addTab(self.cargo_table, "Грузы")

        # --- Типы вагонов ---
        self.wagon_type_table = QTableWidget()
        self.wagon_type_table.setColumnCount(2)
        self.wagon_type_table.setHorizontalHeaderLabels(
            ["ID", "Тип вагона"]
        )
        self.tabs.addTab(self.wagon_type_table, "Типы вагонов")

        btn_refresh = QPushButton("Обновить справочники")
        btn_refresh.clicked.connect(self.load)
        layout.addWidget(btn_refresh)

        self.load()

    def load(self):
        # Станции
        rows = self.db.query(
            "SELECT station_id, esr_code, station_name FROM station ORDER BY station_id"
        )
        self.stations_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.stations_table.setItem(i, 0, QTableWidgetItem(str(r["station_id"])))
            self.stations_table.setItem(i, 1, QTableWidgetItem(r["esr_code"]))
            self.stations_table.setItem(i, 2, QTableWidgetItem(r["station_name"]))

        # Грузы
        rows = self.db.query(
            "SELECT cargo_id, etsng_code, cargo_name FROM cargo ORDER BY cargo_id"
        )
        self.cargo_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.cargo_table.setItem(i, 0, QTableWidgetItem(str(r["cargo_id"])))
            self.cargo_table.setItem(i, 1, QTableWidgetItem(r["etsng_code"]))
            self.cargo_table.setItem(i, 2, QTableWidgetItem(r["cargo_name"]))

        # Типы вагонов
        rows = self.db.query(
            "SELECT wagon_type_id, type_name FROM wagon_type ORDER BY wagon_type_id"
        )
        self.wagon_type_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.wagon_type_table.setItem(i, 0, QTableWidgetItem(str(r["wagon_type_id"])))
            self.wagon_type_table.setItem(i, 1, QTableWidgetItem(r["type_name"]))