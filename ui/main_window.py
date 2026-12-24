from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFrame, QMessageBox
)
from PyQt5.QtCore import Qt

from ui.orders import OrdersWidget
from ui.wagons import WagonsWidget
from ui.payments import PaymentsWidget
from ui.references import ReferencesWidget
from ui.users import UsersWidget


class MainWindow(QMainWindow):
    def __init__(self, db, user):
        super().__init__()
        self.db = db
        self.user = user
        self.current_widget = None

        self.setWindowTitle(
            f'ИС "Учет перевозки грузов на грузовых поездах" '
            f'[Пользователь: {user["full_name"]} | {user["role_name"]}]'
        )
        self.resize(1100, 700)

        self.root = QWidget()
        self.setCentralWidget(self.root)
        self.root_layout = QVBoxLayout(self.root)
        self.root_layout.setContentsMargins(0, 0, 0, 0)
        self.root_layout.setSpacing(0)

        # Шапка
        self.header = QFrame()
        self.header.setFrameShape(QFrame.Box)
        self.header.setLineWidth(2)
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(10, 6, 10, 6)

        self.title_label = QLabel(
            f'ИС "Учет перевозки грузов на грузовых поездах" '
            f'[Пользователь: {user["full_name"]}]'
        )
        self.title_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()

        self.root_layout.addWidget(self.header)

        # Контент
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(20, 20, 20, 20)
        self.root_layout.addWidget(self.content)

        self.show_menu()

    def clear_content(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def show_menu(self):
        self.clear_content()
        self.header.setVisible(True)
        self.title_label.setText(
            f'ИС "Учет перевозки грузов на грузовых поездах" '
            f'[Пользователь: {self.user["full_name"]}]'
        )

        role = self.user["role_name"]
        items = [
            ("Оформление заявок и накладных", OrdersWidget, {"оператор станции", "диспетчер", "экономист"}),
            ("Формирование поездов и вагонов", WagonsWidget, {"диспетчер", "оператор станции"}),
            ("Расчет провозной платы и взаиморасчеты", PaymentsWidget, {"экономист"}),
            ("Справочники (НСИ: Станции, Грузы, Вагоны)", ReferencesWidget, {"администратор"}),
            ("Отчеты и аналитика", None, {"руководитель", "администратор"}),
            ("Пользователи", UsersWidget, {"администратор"}),
        ]

        for title, widget_cls, allowed in items:
            if role not in allowed and role != "администратор":
                continue
            btn = QPushButton(f"[ {title} ]")
            btn.setStyleSheet(
                "text-align: left; padding: 10px; font-size: 14px; "
                "border: none;"
            )
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(
                lambda checked, t=title, w=widget_cls: self.open_section(t, w)
            )
            self.content_layout.addWidget(btn)

        btn_exit = QPushButton("[Выход]")
        btn_exit.setStyleSheet(
            "text-align: left; padding: 10px; font-size: 14px; border: none;"
        )
        btn_exit.setCursor(Qt.PointingHandCursor)
        btn_exit.clicked.connect(self.close)
        self.content_layout.addWidget(btn_exit)

        self.content_layout.addStretch()

    def open_section(self, title, widget_cls):
        self.clear_content()
        self.header.setVisible(True)

        # Шапка раздела: < Назад в меню | Название
        top = QFrame()
        top.setFrameShape(QFrame.Box)
        top.setLineWidth(2)
        top_layout = QHBoxLayout(top)
        top_layout.setContentsMargins(10, 6, 10, 6)

        btn_back = QPushButton("[ < Назад в меню ]")
        btn_back.clicked.connect(self.show_menu)
        top_layout.addWidget(btn_back)

        top_layout.addStretch()
        lbl = QLabel(title)
        lbl.setStyleSheet("font-weight: bold; font-size: 14px;")
        top_layout.addWidget(lbl)

        self.content_layout.addWidget(top)

        if widget_cls is None:
            # "Отчеты и аналитика" — заглушка или вызов отчёта
            placeholder = QLabel("Раздел в разработке")
            placeholder.setAlignment(Qt.AlignCenter)
            self.content_layout.addWidget(placeholder)
        else:
            widget = widget_cls(self.db, self.user) if widget_cls is OrdersWidget \
                else widget_cls(self.db)
            self.content_layout.addWidget(widget)